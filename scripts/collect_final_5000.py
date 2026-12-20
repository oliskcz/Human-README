"""Collect final metadata and exact-commit READMEs for candidates 2422-5000 and extend dataset to 5,000."""
from __future__ import annotations
import concurrent.futures as cf, hashlib, json, shutil, subprocess, threading, time, traceback
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import requests

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"; DATA = ROOT / "datasets"; OUT_BASE = ROOT / "raw_readmes" / "all_candidates"; API = "https://api.github.com"

def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def backup(path: Path, backup_name: str):
    b = path.with_name(backup_name)
    if path.exists() and not b.exists():
        shutil.copy2(path, b)

backup(DATA / "collected_readmes_all.jsonl", "collected_readmes_all_2421.jsonl")
backup(MAN / "candidates_final_all.json", "candidates_final_all_2421.json")

class GH:
    def __init__(self):
        self.token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "readme-research-5000"})
        ad = requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16); self.s.mount("https://", ad)
        self.lock = threading.Lock(); self.rate_until = 0.0; self.stats = {"requests": 0, "waits": 0}
    def get(self, url, params=None, retries=8):
        last = None
        for attempt in range(retries):
            with self.lock: w = self.rate_until - time.time()
            if w > 0: time.sleep(w)
            with self.lock: self.stats["requests"] += 1
            try: r = self.s.get(url, params=params, timeout=45)
            except requests.RequestException as e:
                last = e; time.sleep(min(20, 2 ** attempt)); continue
            if r.status_code in (200, 404): return r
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
    def graphql(self, query, retries=6):
        last = None
        for attempt in range(retries):
            try:
                r = requests.post("https://api.github.com/graphql", headers={"Authorization": f"Bearer {self.token}", "User-Agent": "readme-research-5000"}, json={"query": query}, timeout=45)
            except requests.RequestException as e:
                last = e; time.sleep(min(20, 2 ** attempt)); continue
            if r.status_code == 200:
                return r.json()
            if r.status_code in (403, 429):
                time.sleep(20 + attempt * 15); last = RuntimeError(f"GraphQL HTTP {r.status_code}"); continue
            time.sleep(5 + attempt * 5); last = RuntimeError(f"GraphQL HTTP {r.status_code}: {r.text[:160]}")
        raise RuntimeError(str(last))

def fetch_commits_gql(gh: GH, items: list[dict], batch: int = 50) -> dict:
    out = {}
    for start in range(0, len(items), batch):
        chunk = items[start:start + batch]
        parts = []
        for i, c in enumerate(chunk):
            owner, name = c["full_name"].split("/", 1)
            owner = owner.replace('"', '\\"'); name = name.replace('"', '\\"')
            parts.append(f'r{i}: repository(owner: "{owner}", name: "{name}") {{ defaultBranchRef {{ target {{ ... on Commit {{ oid committedDate messageHeadline }} }} }} }}')
        q = "query { " + " ".join(parts) + " }"
        try:
            j = gh.graphql(q)
            data = j.get("data") or {}
            for i, c in enumerate(chunk):
                node = data.get(f"r{i}")
                target = ((node or {}).get("defaultBranchRef") or {}).get("target") if node else None
                if target and target.get("oid"):
                    out[c["candidate_rank"]] = {"sha": target["oid"], "date": target.get("committedDate"), "message": (target.get("messageHeadline") or "")[:200]}
                else:
                    out[c["candidate_rank"]] = {"sha": None, "date": None, "message": None, "error": "missing defaultBranchRef target"}
        except Exception as e:
            for c in chunk:
                out[c["candidate_rank"]] = {"sha": None, "date": None, "message": None, "error": str(e)}
        if (start // batch + 1) % 10 == 0:
            print(f"[gql] commits batch {start + len(chunk)}/{len(items)}", flush=True)
    return out

def url_path(path: str) -> str:
    return "/".join(quote(seg, safe="") for seg in path.split("/"))

def process_new(gh: GH, cand: dict, commit: dict) -> dict:
    rk = cand["candidate_rank"]; full = cand["full_name"]; out_dir = OUT_BASE / f"rank_{rk:04d}"; out_dir.mkdir(parents=True, exist_ok=True)
    rec = dict(cand)
    rec.update({
        "candidate_rank": rk, "final_collection_timestamp": now_iso(), "collection_status": "error",
        "latest_commit_sha": commit.get("sha"), "latest_commit_date": commit.get("date"), "latest_commit_message": commit.get("message"),
        "languages": {}, "language_count": 0, "primary_language_share": None,
        "readme_final_filename": None, "readme_final_local_path": None, "readme_source_url": None, "readme_github_url": None,
        "readme_content_sha256": None, "readme_char_count": None, "readme_word_count": None, "readme_line_count": None,
        "readme_size_bytes": None, "readme_cache_match": None, "readme_fetch_mode": None,
        "readme_final_collection_timestamp": now_iso(), "readme_final_error": None,
        "in_top_1000_final": False, "top_1000_rank": None,
    })
    try:
        rl = gh.get(f"{API}/repos/{full}/languages")
        langs = rl.json() if rl.status_code == 200 and isinstance(rl.json(), dict) else {}
        langs = {k: int(v) for k, v in sorted(langs.items(), key=lambda kv: -kv[1])}
        rec["languages"] = langs; rec["language_count"] = len(langs)
        total = sum(langs.values()) or 0; primary = cand.get("language")
        if primary and total: rec["primary_language_share"] = round(langs.get(primary, 0) / total, 4)
        if cand.get("readme_collection_status") == "missing" or not cand.get("readme_path"):
            rec["collection_status"] = "missing_readme"; rec["readme_final_error"] = "README unavailable (candidate collection returned 404)"
            (out_dir / "meta.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
            rec["readme_text"] = ""
            return rec
        sha = rec.get("latest_commit_sha"); path = cand["readme_path"]; filename = cand.get("readme_filename") or "README.md"
        cached_path = ROOT / (cand.get("readme_local_path") or "")
        cached_bytes = cached_path.read_bytes() if cand.get("readme_local_path") and cached_path.exists() else None
        raw_url = f"https://raw.githubusercontent.com/{full}/{sha}/{url_path(path)}" if sha else f"https://raw.githubusercontent.com/{full}/{cand.get('default_branch') or 'main'}/{url_path(path)}"
        raw = gh.s.get(raw_url, timeout=60, headers={"User-Agent": "readme-research-5000"})
        new_bytes = None; fetch_mode = None
        if raw.status_code == 200:
            new_bytes = raw.content; fetch_mode = "raw_at_commit_sha" if sha else "raw_at_default_branch"
        elif cached_bytes is not None:
            new_bytes = cached_bytes; fetch_mode = "cached_candidate_readme"; raw_url = cand.get("readme_source_url") or raw_url
        if new_bytes is None:
            rec["readme_final_error"] = f"raw README HTTP {raw.status_code} and no cache"
            (out_dir / "meta.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
            rec["readme_text"] = ""
            return rec
        rec["readme_cache_match"] = (cached_bytes is not None and new_bytes == cached_bytes)
        safe = "".join(ch if ch.isalnum() or ch in "._-+" else "_" for ch in Path(filename).name) or "README.md"
        fp = out_dir / safe; fp.write_bytes(new_bytes)
        text = new_bytes.decode("utf-8", errors="replace")
        rec.update({"collection_status": "ok", "readme_final_filename": filename, "readme_final_local_path": str(fp.relative_to(ROOT)).replace("\\", "/"),
                    "readme_source_url": raw_url if fetch_mode != "cached_candidate_readme" else (cand.get("readme_source_url") or raw_url),
                    "readme_github_url": f"https://github.com/{full}/blob/{sha}/{url_path(path)}" if sha else None,
                    "readme_content_sha256": hashlib.sha256(new_bytes).hexdigest(), "readme_char_count": len(text), "readme_word_count": len(text.split()),
                    "readme_line_count": text.count("\n") + (0 if text.endswith("\n") else 1), "readme_size_bytes": len(new_bytes), "readme_fetch_mode": fetch_mode})
        meta = {k: v for k, v in rec.items() if k != "readme_text"}
        (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        rec["readme_text"] = text
        return rec
    except Exception as e:
        rec["readme_final_error"] = f"{type(e).__name__}: {e}"; rec["traceback_tail"] = traceback.format_exc()[-400:]
        meta = {k: v for k, v in rec.items() if k != "readme_text"}
        (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        rec["readme_text"] = ""
        return rec

def main():
    started = time.time()
    cands = json.loads((MAN / "candidates.json").read_text(encoding="utf-8")); assert len(cands) == 5000
    old_recs = [json.loads(l) for l in (DATA / "collected_readmes_all_2421.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
    old_by_cand = {r["candidate_rank"]: r for r in old_recs}; assert len(old_by_cand) == 2421
    new_cands = [c for c in cands if c["candidate_rank"] > 2421]
    gh = GH()
    print("fetching GraphQL commits for", len(new_cands), flush=True)
    commits = fetch_commits_gql(gh, new_cands)
    print("commit records:", len(commits), "missing sha:", sum(1 for v in commits.values() if not v.get("sha")), flush=True)
    rl = gh.get(f"{API}/rate_limit").json(); print("core remaining before languages:", rl["resources"]["core"]["remaining"], flush=True)
    new_results = {}
    errors = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(process_new, gh, c, commits.get(c["candidate_rank"], {})): c for c in new_cands}
        done = 0
        for fut in cf.as_completed(futs):
            c = futs[fut]
            try: rec = fut.result()
            except Exception as e:
                rec = dict(c); rec.update({"candidate_rank": c["candidate_rank"], "collection_status": "error", "readme_final_error": f"{type(e).__name__}: {e}", "readme_text": "", "in_top_1000_final": False, "top_1000_rank": None})
            new_results[rec["candidate_rank"]] = rec
            if rec.get("collection_status") != "ok": errors.append({"candidate_rank": rec["candidate_rank"], "full_name": rec["full_name"], "status": rec.get("collection_status"), "error": rec.get("readme_final_error")})
            done += 1
            if done % 200 == 0 or done == len(new_cands):
                ok = sum(1 for x in new_results.values() if x.get("collection_status") == "ok")
                print(f"[final5000] {done}/{len(new_cands)} ok={ok} nonok={len(errors)} api={gh.stats['requests']} waits={gh.stats['waits']}", flush=True)
    all_recs = [old_by_cand[r] for r in range(1, 2422)] + [new_results[r] for r in range(2422, 5001)]
    all_recs.sort(key=lambda x: x["candidate_rank"]); assert len(all_recs) == 5000
    with (DATA / "collected_readmes_all.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in all_recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    meta = [{k: v for k, v in r.items() if k != "readme_text"} for r in all_recs]
    (MAN / "candidates_final_all.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in all_recs if r.get("collection_status") == "ok")
    missing = sum(1 for r in all_recs if r.get("collection_status") == "missing_readme")
    other = sum(1 for r in all_recs if r.get("collection_status") not in ("ok", "missing_readme"))
    log = {"started_at": now_iso(), "elapsed_seconds": round(time.time() - started, 1), "candidate_count": 5000, "readme_ok": ok, "readme_missing": missing, "readme_other_errors": other,
           "reused_2421": 2421, "new_processed": len(new_cands), "api_requests": gh.stats["requests"], "rate_waits": gh.stats["waits"], "errors": errors}
    (DATA / "collection_log_all.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "collection_errors_all.json").write_text(json.dumps({"errors": errors, "error_count": len(errors)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in log.items() if k != "errors"}, indent=2), flush=True)
    print("non-ok:", errors[:10], flush=True)

if __name__ == "__main__":
    main()
