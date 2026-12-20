"""Collect final commit SHA, languages, and README bytes for ALL remaining candidates.

Reuses the verified top-1,000 final records and extends the dataset to every candidate
rank 1-2421 (2,420 READMEs + 1 documented missing README).
Outputs:
  datasets/collected_readmes_all.jsonl
  manifest/candidates_final_all.json
  datasets/collection_errors_all.json
  raw_readmes/all_candidates/rank_XXXX/<README>
"""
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
OUT_BASE = ROOT / "raw_readmes" / "all_candidates"
API = "https://api.github.com"
STARTED_TS = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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
        self.stats = {"api_requests": 0, "rate_waits": 0}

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
                self.stats["api_requests"] += 1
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


def process_one(client: GitHub, cand: dict) -> dict:
    rank = cand["candidate_rank"]
    full = cand["full_name"]
    out_dir = OUT_BASE / f"rank_{rank:04d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    rec = dict(cand)
    rec.update({
        "candidate_rank": rank,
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
        "readme_final_error": None,
    })
    try:
        branch = cand.get("default_branch") or "main"
        r = client.get(f"{API}/repos/{full}/commits", params={"sha": branch, "per_page": 1})
        if r.status_code == 200:
            items = r.json()
            if items:
                cm = items[0]
                rec["latest_commit_sha"] = cm["sha"]
                rec["latest_commit_date"] = (cm.get("commit", {}).get("committer") or {}).get("date") or (cm.get("commit", {}).get("author") or {}).get("date")
                rec["latest_commit_message"] = (cm.get("commit", {}).get("message") or "").splitlines()[0][:200]
        else:
            rec["latest_commit_error"] = f"HTTP {r.status_code}: {r.text[:160]}"

        rl = client.get(f"{API}/repos/{full}/languages")
        langs = rl.json() if rl.status_code == 200 and isinstance(rl.json(), dict) else {}
        langs = {k: int(v) for k, v in sorted(langs.items(), key=lambda kv: -kv[1])}
        rec["languages"] = langs
        rec["language_count"] = len(langs)
        total_bytes = sum(langs.values()) or 0
        primary = cand.get("language")
        if primary and total_bytes:
            rec["primary_language_share"] = round(langs.get(primary, 0) / total_bytes, 4)

        path = cand.get("readme_path")
        filename = cand.get("readme_filename") or "README.md"
        cached_bytes = None
        cache_path = ROOT / (cand.get("readme_local_path") or "")
        if cand.get("readme_local_path") and cache_path.exists():
            cached_bytes = cache_path.read_bytes()
        if cand.get("readme_collection_status") == "missing" or not path:
            rec["collection_status"] = "missing_readme"
            rec["readme_final_error"] = "README unavailable (candidate collection returned 404)"
            meta = {k: v for k, v in rec.items() if k != "readme_text"}
            (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
            rec["readme_text"] = ""
            return rec

        sha = rec.get("latest_commit_sha")
        new_bytes = None
        fetch_mode = None
        if sha:
            raw_url = f"https://raw.githubusercontent.com/{full}/{sha}/{url_path(path)}"
            raw = client.session.get(raw_url, timeout=60, headers={"User-Agent": "readme-research-orchestrator"})
            if raw.status_code == 200:
                new_bytes = raw.content
                fetch_mode = "raw_at_commit_sha"
            elif cached_bytes is not None:
                new_bytes = cached_bytes
                fetch_mode = "cached_candidate_readme"
                raw_url = f"https://raw.githubusercontent.com/{full}/{branch}/{url_path(path)}"
            else:
                rec["readme_final_error"] = f"raw README HTTP {raw.status_code} and no cache"
        elif cached_bytes is not None:
            new_bytes = cached_bytes
            fetch_mode = "cached_candidate_readme"
            # Source URL remains the candidate download URL recorded earlier.
        if new_bytes is None:
            rec["collection_status"] = "error"
            meta = {k: v for k, v in rec.items() if k != "readme_text"}
            (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
            rec["readme_text"] = ""
            return rec
        rec["readme_cache_match"] = (cached_bytes is not None and new_bytes == cached_bytes)
        safe_filename = "".join(ch if ch.isalnum() or ch in "._-+" else "_" for ch in Path(filename).name) or "README.md"
        final_path = out_dir / safe_filename
        final_path.write_bytes(new_bytes)
        text = new_bytes.decode("utf-8", errors="replace")
        source_url = (rec.get("readme_source_url") if fetch_mode == "cached_candidate_readme" and not sha else
                      (f"https://raw.githubusercontent.com/{full}/{sha}/{url_path(path)}" if sha else cand.get("readme_download_url")))
        rec.update({
            "collection_status": "ok",
            "readme_final_filename": filename,
            "readme_final_local_path": str(final_path.relative_to(ROOT)).replace("\\", "/"),
            "readme_source_url": source_url,
            "readme_github_url": f"https://github.com/{full}/blob/{sha}/{url_path(path)}" if sha else None,
            "readme_content_sha256": hashlib.sha256(new_bytes).hexdigest(),
            "readme_char_count": len(text),
            "readme_word_count": len(text.split()),
            "readme_line_count": text.count("\n") + (0 if text.endswith("\n") else 1),
            "readme_size_bytes": len(new_bytes),
            "readme_fetch_mode": fetch_mode,
        })
        meta = {k: v for k, v in rec.items() if k != "readme_text"}
        (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        rec["readme_text"] = text
        return rec
    except Exception as e:
        rec["readme_final_error"] = f"{type(e).__name__}: {e}"
        rec["traceback_tail"] = traceback.format_exc()[-500:]
        meta = {k: v for k, v in rec.items() if k != "readme_text"}
        (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        rec["readme_text"] = ""
        return rec


def main() -> None:
    started = time.time()
    cands = json.loads((MAN / "candidates.json").read_text(encoding="utf-8"))
    assert len(cands) == 2421
    top_records = [json.loads(l) for l in (DATA / "collected_readmes.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    top_by_cand = {r["eligible_candidate_rank"]: r for r in top_records}
    assert len(top_by_cand) == 1000
    records = []
    remaining = []
    for c in cands:
        rk = c["candidate_rank"]
        if rk in top_by_cand:
            r = dict(top_by_cand[rk])
            r["candidate_rank"] = rk
            r["in_top_1000_final"] = True
            r["top_1000_rank"] = r["global_rank"]
            records.append(r)
        else:
            remaining.append(c)
    print(f"reuse top-1000 records: {len(records)}; remaining to collect: {len(remaining)}", flush=True)
    client = GitHub()
    rl = client.get(f"{API}/rate_limit").json()
    print("start core remaining:", rl["resources"]["core"]["remaining"], flush=True)
    results = []
    errors = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(process_one, client, c): c for c in remaining}
        done = 0
        for fut in cf.as_completed(futs):
            c = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:
                rec = dict(c)
                rec.update({"candidate_rank": c["candidate_rank"], "collection_status": "error", "readme_final_error": f"{type(e).__name__}: {e}", "readme_text": ""})
            rec["in_top_1000_final"] = False
            rec["top_1000_rank"] = None
            results.append(rec)
            if rec.get("collection_status") != "ok":
                errors.append({"candidate_rank": rec["candidate_rank"], "full_name": rec["full_name"], "status": rec.get("collection_status"), "error": rec.get("readme_final_error")})
            done += 1
            if done % 100 == 0 or done == len(remaining):
                ok = sum(1 for r in results if r.get("collection_status") == "ok")
                print(f"[all] {done}/{len(remaining)} done, ok={ok}, non-ok={len(errors)}, api_requests={client.stats['api_requests']}, waits={client.stats['rate_waits']}", flush=True)
    records.extend(results)
    records.sort(key=lambda x: x["candidate_rank"])
    assert len(records) == 2421 and [r["candidate_rank"] for r in records] == list(range(1, 2422))
    assert len({r["full_name"] for r in records}) == 2421
    with (DATA / "collected_readmes_all.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    meta_records = [{k: v for k, v in r.items() if k != "readme_text"} for r in records]
    (MAN / "candidates_final_all.json").write_text(json.dumps(meta_records, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in records if r.get("collection_status") == "ok")
    missing = sum(1 for r in records if r.get("collection_status") == "missing_readme")
    other_err = sum(1 for r in records if r.get("collection_status") not in ("ok", "missing_readme"))
    summary = {
        "started_at": STARTED_TS,
        "finished_at": now_iso(),
        "elapsed_seconds": round(time.time() - started, 1),
        "candidate_count": len(records),
        "readme_ok": ok,
        "readme_missing": missing,
        "readme_other_errors": other_err,
        "reused_top_1000": len(top_by_cand),
        "newly_collected_candidates": len(remaining),
        "api_requests_this_run": client.stats["api_requests"],
        "rate_limit_waits": client.stats["rate_waits"],
        "total_readme_chars": sum((r.get("readme_char_count") or 0) for r in records if r.get("collection_status") == "ok"),
        "errors": errors,
    }
    (DATA / "collection_log_all.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "collection_errors_all.json").write_text(json.dumps({"errors": errors, "error_count": len(errors)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "errors"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
