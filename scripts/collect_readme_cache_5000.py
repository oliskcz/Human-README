"""Fetch primary README cache for new candidates ranks 2422-5000 via GitHub /readme API."""
from __future__ import annotations
import base64, concurrent.futures as cf, json, subprocess, threading, time, traceback
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import requests

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"
CAND_DIR = ROOT / "raw_readmes" / "candidates"
API = "https://api.github.com"

def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

class GH:
    def __init__(self):
        self.token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "readme-research-5000"})
        ad = requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16)
        self.s.mount("https://", ad)
        self.lock = threading.Lock(); self.rate_until = 0.0; self.stats = {"requests": 0, "waits": 0}
    def get(self, url, params=None, retries=7):
        last = None
        for attempt in range(retries):
            with self.lock:
                w = self.rate_until - time.time()
            if w > 0:
                time.sleep(w)
            with self.lock:
                self.stats["requests"] += 1
            try:
                r = self.s.get(url, params=params, timeout=45)
            except requests.RequestException as e:
                last = e; time.sleep(min(20, 2 ** attempt)); continue
            if r.status_code == 200 or r.status_code == 404:
                return r
            if r.status_code in (403, 429):
                reset = r.headers.get("x-ratelimit-reset"); rem = r.headers.get("x-ratelimit-remaining"); ra = r.headers.get("retry-after")
                wait = 10 + attempt * 10
                if ra and ra.isdigit(): wait = int(ra) + 2
                elif rem == "0" and reset and reset.isdigit(): wait = max(2.0, int(reset) - time.time() + 2)
                wait = min(wait, 900)
                with self.lock:
                    if self.rate_until < time.time() + wait:
                        self.rate_until = time.time() + wait; self.stats["waits"] += 1
                last = RuntimeError(f"HTTP {r.status_code} rate limit"); continue
            if r.status_code >= 500 or r.status_code == 422:
                time.sleep(min(20, 2 ** attempt + 1)); last = RuntimeError(f"HTTP {r.status_code}"); continue
            return r
        raise RuntimeError(f"failed {url}: {last}")

def fetch_one(gh, cand):
    rank = cand["candidate_rank"]; full = cand["full_name"]
    out_dir = CAND_DIR / f"rank_{rank:04d}"; out_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "meta.json"
    if meta_path.exists():
        try:
            loaded = json.loads(meta_path.read_text(encoding="utf-8"))
            if loaded.get("readme_collection_status") in ("ok", "missing"):
                return loaded
        except Exception:
            pass
    rec = dict(cand)
    rec.update({"readme_collection_timestamp": now_iso(), "readme_collection_status": "error", "readme_filename": None, "readme_path": None,
                "readme_blob_sha": None, "readme_size_bytes": None, "readme_char_count": None, "readme_word_count": None,
                "readme_html_url": None, "readme_download_url": None, "readme_api_url": None, "readme_source_url": None,
                "readme_local_path": None, "readme_error": None, "readme_collection_method": "api_readme"})
    try:
        r = gh.get(f"{API}/repos/{full}/readme")
        if r.status_code == 404:
            rec["readme_collection_status"] = "missing"; rec["readme_error"] = "README endpoint returned 404"
        elif r.status_code != 200:
            rec["readme_error"] = f"HTTP {r.status_code}: {r.text[:200]}"
        else:
            j = r.json(); content = j.get("content") or ""; enc = j.get("encoding"); raw = None
            if enc == "base64" and content:
                raw = base64.b64decode(content)
            elif j.get("download_url"):
                rr = requests.get(j["download_url"], timeout=60, headers={"User-Agent": "readme-research-5000"})
                if rr.status_code == 200: raw = rr.content
                else: rec["readme_error"] = f"download_url HTTP {rr.status_code}"
            if raw is None:
                rec["readme_error"] = rec.get("readme_error") or "README content unavailable"
            else:
                filename = Path(j.get("name") or "README.md").name
                safe = "".join(ch if ch.isalnum() or ch in "._-+" else "_" for ch in filename) or "README.md"
                fp = out_dir / safe; fp.write_bytes(raw)
                text = raw.decode("utf-8", errors="replace")
                rec.update({"readme_collection_status": "ok", "readme_filename": filename, "readme_path": j.get("path"),
                            "readme_blob_sha": j.get("sha"), "readme_size_bytes": len(raw), "readme_char_count": len(text),
                            "readme_word_count": len(text.split()), "readme_html_url": j.get("html_url"),
                            "readme_download_url": j.get("download_url"), "readme_api_url": j.get("url"),
                            "readme_source_url": j.get("download_url") or j.get("html_url"),
                            "readme_local_path": str(fp.relative_to(ROOT)).replace("\\", "/")})
    except Exception as e:
        rec["readme_error"] = f"{type(e).__name__}: {e}"; rec["traceback_tail"] = traceback.format_exc()[-400:]
    meta_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    return rec

def main():
    started = time.time()
    rows = json.loads((MAN / "candidates.json").read_text(encoding="utf-8"))
    assert len(rows) == 5000
    g = GH()
    rl = g.get(f"{API}/rate_limit").json()
    print("core remaining at start:", rl["resources"]["core"]["remaining"], flush=True)
    targets = [r for r in rows if r["candidate_rank"] > 2421]
    results = {}
    errors = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_one, g, r): r for r in targets}
        done = 0
        for fut in cf.as_completed(futs):
            c = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:
                rec = dict(c); rec.update({"readme_collection_status": "error", "readme_error": f"{type(e).__name__}: {e}"})
            results[rec["candidate_rank"]] = rec
            if rec.get("readme_collection_status") != "ok":
                errors.append({"candidate_rank": rec["candidate_rank"], "full_name": rec["full_name"], "status": rec.get("readme_collection_status"), "error": rec.get("readme_error")})
            done += 1
            if done % 200 == 0 or done == len(targets):
                ok = sum(1 for x in results.values() if x.get("readme_collection_status") == "ok")
                print(f"[cache] {done}/{len(targets)} ok={ok} nonok={len(errors)} api={g.stats['requests']} waits={g.stats['waits']}", flush=True)
    merged = []
    for r in rows:
        merged.append(results.get(r["candidate_rank"], r))
    assert len(merged) == 5000
    (MAN / "candidates.json").write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    (MAN / "candidates_5000.json").write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    log = {"generated_at": now_iso(), "elapsed_seconds": round(time.time() - started, 1), "new_candidates": len(targets),
           "new_ok": sum(1 for r in targets if results[r["candidate_rank"]].get("readme_collection_status") == "ok"),
           "new_missing": sum(1 for r in targets if results[r["candidate_rank"]].get("readme_collection_status") == "missing"),
           "new_errors": [e for e in errors if e["status"] != "missing"], "all_non_ok": errors, "api_requests": g.stats["requests"], "rate_waits": g.stats["waits"]}
    (ROOT / "datasets" / "candidate_cache_log_5000.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in log.items() if k not in ("all_non_ok", "new_errors")}, indent=2), flush=True)
    print("non-ok count:", len(errors), "first:", errors[:10], flush=True)

if __name__ == "__main__":
    main()
