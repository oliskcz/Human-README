"""Discover the candidate pool of most-starred GitHub repositories and cache READMEs.

Reads a GitHub token from the authenticated GitHub CLI at runtime and never persists it.
Outputs:
  manifest/candidates.json, manifest/candidates.csv
  raw_readmes/candidates/rank_XXXX/<README filename>
  raw_readmes/candidates/rank_XXXX/meta.json
  datasets/candidates_collection_log.json
"""
from __future__ import annotations

import base64
import csv
import json
import subprocess
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest"
CAND_DIR = ROOT / "raw_readmes" / "candidates"
DATASETS = ROOT / "datasets"
for p in (MANIFEST, CAND_DIR, DATASETS):
    p.mkdir(parents=True, exist_ok=True)

API = "https://api.github.com"
COLLECTED_AT = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
PARTITIONS = [
    "stars:>=100000",
    "stars:50000..99999",
    "stars:40000..49999",
    "stars:35000..39999",
    "stars:30000..34999",
    "stars:25000..29999",
    "stars:20000..24999",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class GitHub:
    def __init__(self) -> None:
        self.token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "readme-research-orchestrator",
            }
        )
        self.lock = threading.Lock()
        self.rate_until = 0.0

    def _gate(self) -> None:
        with self.lock:
            wait = self.rate_until - time.time()
        if wait > 0:
            time.sleep(wait)

    def get(self, url: str, params: dict | None = None, max_retries: int = 8):
        last_exc = None
        for attempt in range(max_retries):
            self._gate()
            try:
                r = self.session.get(url, params=params, timeout=45)
            except requests.RequestException as e:
                last_exc = e
                time.sleep(min(30, 2 ** attempt))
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
                    self.rate_until = max(self.rate_until, time.time() + wait)
                time.sleep(min(wait, 30))
                last_exc = RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
                continue
            if r.status_code == 404:
                return r
            if r.status_code >= 500 or r.status_code in (422,):
                time.sleep(min(30, 2 ** attempt + 2))
                last_exc = RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
                continue
            # Other 4xx: return for caller to record
            return r
        if last_exc:
            raise last_exc
        raise RuntimeError(f"Request failed after {max_retries} retries: {url}")


def clean_repo(item: dict, raw_rank: int) -> dict:
    license_info = item.get("license") or {}
    return {
        "candidate_rank": raw_rank,
        "repo_id": item.get("id"),
        "node_id": item.get("node_id"),
        "full_name": item.get("full_name"),
        "owner": (item.get("owner") or {}).get("login"),
        "repo_url": item.get("html_url"),
        "api_url": item.get("url"),
        "stars": item.get("stargazers_count"),
        "forks": item.get("forks_count"),
        "watchers": item.get("watchers_count"),
        "open_issues": item.get("open_issues_count"),
        "description": item.get("description"),
        "language": item.get("language"),
        "topics": item.get("topics") or [],
        "license": license_info.get("spdx_id") or license_info.get("name"),
        "license_name": license_info.get("name"),
        "created_at": item.get("created_at"),
        "updated_at": item.get("updated_at"),
        "pushed_at": item.get("pushed_at"),
        "default_branch": item.get("default_branch"),
        "homepage": item.get("homepage"),
        "size_kb": item.get("size"),
        "is_fork": item.get("fork"),
        "is_archived": item.get("archived"),
        "is_disabled": item.get("disabled"),
        "is_template": item.get("is_template"),
        "has_issues": item.get("has_issues"),
        "has_discussions": item.get("has_discussions"),
        "has_wiki": item.get("has_wiki"),
        "subscribers_count": item.get("subscribers_count"),
        "network_count": item.get("network_count"),
        "search_score": item.get("score"),
    }


def fetch_search(client: GitHub):
    all_items: dict[int, dict] = {}
    meta = []
    for q in PARTITIONS:
        page = 1
        total = None
        got = 0
        while True:
            r = client.get(
                f"{API}/search/repositories",
                params={"q": q, "sort": "stars", "order": "desc", "per_page": 100, "page": page},
            )
            if r.status_code != 200:
                raise RuntimeError(f"Search failed for {q} page {page}: {r.status_code} {r.text[:300]}")
            j = r.json()
            if total is None:
                total = j["total_count"]
                meta.append({"query": q, "total_count": total, "incomplete_results": j["incomplete_results"], "collected_at": now_iso()})
                print(f"[search] {q}: total_count={total}", flush=True)
                if total > 1000:
                    raise RuntimeError(f"Partition {q} has {total} results (>1000); split it further.")
            items = j.get("items", [])
            if not items:
                break
            for it in items:
                all_items[it["id"]] = it
            got += len(items)
            print(f"[search] {q} page {page}: +{len(items)} (got {got}/{total})", flush=True)
            if got >= total or len(items) < 100:
                break
            page += 1
            # Pace search calls gently to remain under the 30/min search quota.
            time.sleep(2.05)
    items = sorted(all_items.values(), key=lambda x: (-int(x.get("stargazers_count") or 0), x["full_name"].lower()))
    return items, meta


def fetch_one_readme(client: GitHub, cand: dict) -> dict:
    rank = cand["candidate_rank"]
    full_name = cand["full_name"]
    out_dir = CAND_DIR / f"rank_{rank:04d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "meta.json"
    if meta_path.exists():
        try:
            loaded = json.loads(meta_path.read_text(encoding="utf-8"))
            if loaded.get("readme_collection_status") in ("ok", "missing"):
                return loaded
        except Exception:
            pass
    ts = now_iso()
    rec = dict(cand)
    rec.update(
        {
            "readme_collection_timestamp": ts,
            "readme_collection_status": "error",
            "readme_filename": None,
            "readme_path": None,
            "readme_blob_sha": None,
            "readme_size_bytes": None,
            "readme_char_count": None,
            "readme_word_count": None,
            "readme_html_url": None,
            "readme_download_url": None,
            "readme_api_url": None,
            "readme_source_url": None,
            "readme_local_path": None,
            "readme_error": None,
        }
    )
    try:
        r = client.get(f"{API}/repos/{full_name}/readme")
        if r.status_code == 404:
            rec["readme_collection_status"] = "missing"
            rec["readme_error"] = "README endpoint returned 404"
        elif r.status_code != 200:
            rec["readme_error"] = f"HTTP {r.status_code}: {r.text[:300]}"
        else:
            j = r.json()
            content = j.get("content") or ""
            encoding = j.get("encoding")
            raw_bytes: bytes | None = None
            if encoding == "base64" and content:
                raw_bytes = base64.b64decode(content)
            elif j.get("download_url"):
                rr = requests.get(j["download_url"], timeout=60, headers={"User-Agent": "readme-research-orchestrator"})
                if rr.status_code == 200:
                    raw_bytes = rr.content
                else:
                    rec["readme_error"] = f"download_url HTTP {rr.status_code}"
            if raw_bytes is None:
                rec["readme_error"] = rec.get("readme_error") or "README content unavailable"
            else:
                filename = Path(j.get("name") or "README.md").name
                # Keep original bytes; avoid unusual path characters in filename.
                safe_filename = "".join(ch if ch.isalnum() or ch in "._-+" else "_" for ch in filename) or "README.md"
                file_path = out_dir / safe_filename
                file_path.write_bytes(raw_bytes)
                text = raw_bytes.decode("utf-8", errors="replace")
                rec.update(
                    {
                        "readme_collection_status": "ok",
                        "readme_filename": filename,
                        "readme_path": j.get("path"),
                        "readme_blob_sha": j.get("sha"),
                        "readme_size_bytes": len(raw_bytes),
                        "readme_char_count": len(text),
                        "readme_word_count": len(text.split()),
                        "readme_html_url": j.get("html_url"),
                        "readme_download_url": j.get("download_url"),
                        "readme_api_url": j.get("url"),
                        "readme_source_url": j.get("download_url") or j.get("html_url"),
                        "readme_local_path": str(file_path.relative_to(ROOT)).replace("\\", "/"),
                    }
                )
    except Exception as e:
        rec["readme_error"] = f"{type(e).__name__}: {e}"
        rec["traceback_tail"] = traceback.format_exc()[-500:]
    meta_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    return rec


def main() -> None:
    started = time.time()
    client = GitHub()
    items, search_meta = fetch_search(client)
    search_meta_path = MANIFEST / "search_queries.json"
    search_meta_path.write_text(json.dumps({"collected_at": COLLECTED_AT, "partitions": search_meta}, indent=2), encoding="utf-8")
    print(f"[search] total unique candidates: {len(items)}", flush=True)

    cands = [clean_repo(it, i + 1) for i, it in enumerate(items)]
    (MANIFEST / "candidates_base.json").write_text(json.dumps(cands, ensure_ascii=False, indent=2), encoding="utf-8")

    results = []
    errors = []
    # Fetch READMEs concurrently; client-level gate handles rate-limit responses.
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_one_readme, client, c): c for c in cands}
        done = 0
        for fut in as_completed(futs):
            c = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:
                rec = dict(c)
                rec.update({"readme_collection_status": "error", "readme_error": f"{type(e).__name__}: {e}"})
            results.append(rec)
            if rec.get("readme_collection_status") != "ok":
                errors.append({k: rec.get(k) for k in ("candidate_rank", "full_name", "readme_collection_status", "readme_error")})
            done += 1
            if done % 100 == 0 or done == len(cands):
                ok = sum(1 for x in results if x.get("readme_collection_status") == "ok")
                print(f"[readme] {done}/{len(cands)} fetched, ok={ok}, non-ok={len(errors)}", flush=True)

    results.sort(key=lambda x: x["candidate_rank"])
    (MANIFEST / "candidates.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = [
        "candidate_rank", "full_name", "owner", "repo_url", "stars", "description", "language",
        "readme_collection_status", "readme_filename", "readme_path", "readme_char_count",
        "readme_word_count", "readme_size_bytes", "readme_blob_sha", "readme_source_url", "readme_error",
    ]
    with (MANIFEST / "candidates.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for rec in results:
            row = dict(rec)
            if isinstance(row.get("description"), str):
                row["description"] = row["description"].replace("\n", " ")[:500]
            w.writerow(row)
    log = {
        "collected_at": COLLECTED_AT,
        "finished_at": now_iso(),
        "elapsed_seconds": round(time.time() - started, 1),
        "search_partitions": search_meta,
        "candidate_count": len(results),
        "readme_ok": sum(1 for x in results if x.get("readme_collection_status") == "ok"),
        "readme_missing": sum(1 for x in results if x.get("readme_collection_status") == "missing"),
        "readme_error": sum(1 for x in results if x.get("readme_collection_status") == "error"),
        "errors": errors,
    }
    (DATASETS / "candidates_collection_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: log[k] for k in ("candidate_count", "readme_ok", "readme_missing", "readme_error", "elapsed_seconds")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
