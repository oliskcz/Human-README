"""Collect exact final metadata, HEAD commit SHAs, language breakdowns, and README bytes for the top 1,000."""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import subprocess
import threading
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"
DATA = ROOT / "datasets"
FINAL_DIR = ROOT / "raw_readmes"
API = "https://api.github.com"
COLLECTION_TS = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class GitHub:
    def __init__(self) -> None:
        self.token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "readme-research-orchestrator",
        })
        ad = requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16)
        self.session.mount("https://", ad)
        self.lock = threading.Lock()
        self.rate_until = 0.0
        self.stats = {"requests": 0, "rate_waits": 0}

    def _gate(self) -> None:
        with self.lock:
            wait = self.rate_until - time.time()
        if wait > 0:
            time.sleep(wait)

    def get(self, url: str, params: dict | None = None, max_retries: int = 7):
        last = None
        for attempt in range(max_retries):
            self._gate()
            with self.lock:
                self.stats["requests"] += 1
            try:
                r = self.session.get(url, params=params, timeout=45)
            except requests.RequestException as e:
                last = e
                time.sleep(min(20, 2 ** attempt))
                continue
            if r.status_code == 200:
                return r
            if r.status_code in (403, 429):
                remaining = r.headers.get("x-ratelimit-remaining")
                reset = r.headers.get("x-ratelimit-reset")
                retry_after = r.headers.get("retry-after")
                wait = 10 + attempt * 10
                if retry_after and retry_after.isdigit():
                    wait = int(retry_after) + 2
                elif remaining == "0" and reset and reset.isdigit():
                    wait = max(2.0, int(reset) - time.time() + 2)
                wait = min(wait, 900)
                with self.lock:
                    if self.rate_until < time.time() + wait:
                        self.rate_until = time.time() + wait
                        self.stats["rate_waits"] += 1
                last = RuntimeError(f"HTTP {r.status_code}: {r.text[:160]}")
                continue
            if r.status_code == 404:
                return r
            if r.status_code >= 500 or r.status_code == 422:
                time.sleep(min(20, 2 ** attempt + 1))
                last = RuntimeError(f"HTTP {r.status_code}: {r.text[:160]}")
                continue
            return r
        raise RuntimeError(f"request failed: {last}")


def url_path(path: str) -> str:
    return "/".join(quote(seg, safe="") for seg in path.split("/"))


def process_one(client: GitHub, repo: dict) -> dict:
    rank = repo["global_rank"]
    full = repo["full_name"]
    out_dir = FINAL_DIR / f"rank_{rank:04d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    rec = dict(repo)
    rec.update({
        "final_collection_timestamp": now_iso(),
        "collection_status": "error",
        "latest_commit_sha": None,
        "latest_commit_date": None,
        "latest_commit_message": None,
        "languages": {},
        "language_count": 0,
        "primary_language_share": None,
        "readme_final_filename": None,
        "readme_final_local_path": None,
        "readme_source_url": None,
        "readme_github_url": None,
        "readme_content_sha256": None,
        "readme_char_count": None,
        "readme_word_count": None,
        "readme_line_count": None,
        "readme_size_bytes": None,
        "readme_cache_match": None,
        "readme_fetch_mode": None,
        "readme_final_collection_timestamp": now_iso(),
        "readme_error": None,
    })
    try:
        branch = repo.get("default_branch") or "main"
        r = client.get(f"{API}/repos/{full}/commits", params={"sha": branch, "per_page": 1})
        if r.status_code != 200:
            raise RuntimeError(f"commits HTTP {r.status_code}: {r.text[:160]}")
        items = r.json()
        if not items:
            raise RuntimeError("commits endpoint returned empty list")
        cm = items[0]
        sha = cm["sha"]
        cdate = (cm.get("commit", {}).get("committer") or {}).get("date") or (cm.get("commit", {}).get("author") or {}).get("date")
        cmsg = (cm.get("commit", {}).get("message") or "").splitlines()[0][:200]
        rec["latest_commit_sha"] = sha
        rec["latest_commit_date"] = cdate
        rec["latest_commit_message"] = cmsg

        rl = client.get(f"{API}/repos/{full}/languages")
        langs = rl.json() if rl.status_code == 200 and isinstance(rl.json(), dict) else {}
        langs = {k: int(v) for k, v in sorted(langs.items(), key=lambda kv: -kv[1])}
        rec["languages"] = langs
        rec["language_count"] = len(langs)
        total_bytes = sum(langs.values()) or 0
        primary = repo.get("language")
        if primary and total_bytes:
            rec["primary_language_share"] = round(langs.get(primary, 0) / total_bytes, 4)

        path = repo.get("readme_path")
        filename = repo.get("readme_filename") or "README.md"
        if not path:
            raise RuntimeError("missing readme_path in candidate metadata")
        raw_url = f"https://raw.githubusercontent.com/{full}/{sha}/{url_path(path)}"
        raw = client.session.get(raw_url, timeout=60, headers={"User-Agent": "readme-research-orchestrator"})
        cached_bytes = None
        cache_path = ROOT / (repo.get("readme_local_path") or "")
        if cache_path.exists():
            cached_bytes = cache_path.read_bytes()
        new_bytes = None
        if raw.status_code == 200:
            new_bytes = raw.content
            rec["readme_fetch_mode"] = "raw_at_commit_sha"
        elif cached_bytes is not None:
            new_bytes = cached_bytes
            rec["readme_fetch_mode"] = "cached_candidate_readme"
        else:
            raise RuntimeError(f"raw README HTTP {raw.status_code} and no cache")
        rec["readme_cache_match"] = (cached_bytes is not None and new_bytes == cached_bytes)
        safe_filename = "".join(ch if ch.isalnum() or ch in "._-+" else "_" for ch in Path(filename).name) or "README.md"
        final_path = out_dir / safe_filename
        final_path.write_bytes(new_bytes)
        # Also keep a stable README.md copy only when extension is .md and name differs? No: preserve exact filename.
        text = new_bytes.decode("utf-8", errors="replace")
        rec.update({
            "collection_status": "ok",
            "readme_final_filename": filename,
            "readme_final_local_path": str(final_path.relative_to(ROOT)).replace("\\", "/"),
            "readme_source_url": raw_url,
            "readme_github_url": f"https://github.com/{full}/blob/{sha}/{url_path(path)}",
            "readme_content_sha256": hashlib.sha256(new_bytes).hexdigest(),
            "readme_char_count": len(text),
            "readme_word_count": len(text.split()),
            "readme_line_count": text.count("\n") + (0 if text.endswith("\n") else 1),
            "readme_size_bytes": len(new_bytes),
        })
        rec = {k: v for k, v in rec.items() if k != "readme_text"}
        rec["readme_text"] = text
    except Exception as e:
        rec["readme_error"] = f"{type(e).__name__}: {e}"
        rec["traceback_tail"] = traceback.format_exc()[-500:]
    meta = {k: v for k, v in rec.items() if k != "readme_text"}
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return rec


def main() -> None:
    started = time.time()
    repos = json.loads((MAN / "repositories_final.json").read_text(encoding="utf-8"))
    assert len(repos) == 1000
    client = GitHub()
    rl = client.get(f"{API}/rate_limit").json()
    print("start core remaining:", rl["resources"]["core"]["remaining"], flush=True)
    results = []
    errors = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(process_one, client, r): r for r in repos}
        done = 0
        for fut in cf.as_completed(futs):
            repo = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:
                rec = dict(repo)
                rec.update({"collection_status": "error", "readme_error": f"{type(e).__name__}: {e}"})
            results.append(rec)
            if rec.get("collection_status") != "ok":
                errors.append({"global_rank": rec["global_rank"], "full_name": rec["full_name"], "error": rec.get("readme_error")})
            done += 1
            if done % 50 == 0 or done == 1000:
                ok = sum(1 for x in results if x.get("collection_status") == "ok")
                print(f"[final] {done}/1000 done, ok={ok}, errors={len(errors)}, api_requests={client.stats['requests']}, waits={client.stats['rate_waits']}", flush=True)

    results.sort(key=lambda x: x["global_rank"])
    assert len(results) == 1000 and [r["global_rank"] for r in results] == list(range(1, 1001))
    # Write JSONL with full README text
    with (DATA / "collected_readmes.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for rec in results:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    # Metadata-only JSON
    meta_records = [{k: v for k, v in r.items() if k != "readme_text"} for r in results]
    (MAN / "repositories_final.json").write_text(json.dumps(meta_records, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "collection_errors.json").write_text(json.dumps({
        "collection_timestamp": COLLECTION_TS,
        "errors": errors,
        "error_count": len(errors),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in results if r.get("collection_status") == "ok")
    cache_match = sum(1 for r in results if r.get("readme_cache_match") is True)
    raw_mode = sum(1 for r in results if r.get("readme_fetch_mode") == "raw_at_commit_sha")
    meta = {
        "collection_timestamp": COLLECTION_TS,
        "finished_at": now_iso(),
        "elapsed_seconds": round(time.time() - started, 1),
        "api_requests": client.stats["requests"],
        "rate_limit_waits": client.stats["rate_waits"],
        "repositories_target": 1000,
        "repositories_collected": len(results),
        "readme_ok": ok,
        "readme_errors": len(errors),
        "readme_cache_match": cache_match,
        "readme_fetched_raw_at_commit": raw_mode,
        "total_readme_chars": sum(r.get("readme_char_count") or 0 for r in results),
        "total_readme_words": sum(r.get("readme_word_count") or 0 for r in results),
        "readme_char_min": min((r.get("readme_char_count") or 0) for r in results),
        "readme_char_max": max((r.get("readme_char_count") or 0) for r in results),
        "files": {
            "collected_readmes_jsonl": "datasets/collected_readmes.jsonl",
            "metadata_json": "datasets/metadata.json",
            "collection_errors_json": "datasets/collection_errors.json",
            "final_manifest_json": "manifest/repositories_final.json",
            "raw_readmes_dir": "raw_readmes/rank_XXXX/",
        },
        "note": "README bytes were fetched from raw.githubusercontent.com at the recorded latest_commit_sha; original bytes and filenames are preserved under raw_readmes/rank_XXXX/.",
    }
    (DATA / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "collection_log.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2), flush=True)


if __name__ == "__main__":
    main()
