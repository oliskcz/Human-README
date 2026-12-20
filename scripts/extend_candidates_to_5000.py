"""Extend the candidate pool to exactly 5,000 repositories (non-overlapping star partitions)."""
from __future__ import annotations
import json, shutil, subprocess, time
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"
API = "https://api.github.com"
TARGET = 5000
EXISTING = MAN / "candidates_2421.json"
if not EXISTING.exists():
    shutil.copy2(MAN / "candidates.json", EXISTING)
existing = json.loads(EXISTING.read_text(encoding="utf-8"))
assert len(existing) == 2421
existing_ids = {c["repo_id"] for c in existing}
existing_names = {c["full_name"] for c in existing}

token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
s = requests.Session()
s.headers.update({"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "readme-research-5000"})

BANDS = [
    ("stars:19000..20000", 19000, 20000),
    ("stars:18000..18999", 18000, 18999),
    ("stars:17000..17999", 17000, 17999),
    ("stars:16000..16999", 16000, 16999),
    ("stars:15000..15999", 15000, 15999),
    ("stars:14000..14999", 14000, 14999),
    ("stars:13000..13999", 13000, 13999),
    ("stars:12000..12999", 12000, 12999),
    ("stars:11001..11999", 11001, 11999),
]

def search_get(q, page, per_page=100):
    for attempt in range(8):
        r = s.get(f"{API}/search/repositories", params={"q": q, "sort": "stars", "order": "desc", "per_page": per_page, "page": page}, timeout=45)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (403, 429):
            reset = r.headers.get("x-ratelimit-reset")
            wait = 20 + attempt * 15
            if reset and reset.isdigit():
                wait = max(wait, min(120, int(reset) - time.time() + 2))
            print(f"[search] rate limited on {q} p{page}: sleeping {wait:.0f}s", flush=True)
            time.sleep(min(wait, 120))
            continue
        time.sleep(5 + attempt * 5)
    raise RuntimeError(f"search failed {q} page {page}: {r.status_code} {r.text[:200]}")

new_items = {}
query_meta = []
for q, lo, hi in BANDS:
    page = 1
    total = None
    got = 0
    while True:
        j = search_get(q, page)
        if total is None:
            total = j["total_count"]
            query_meta.append({"query": q, "total_count": total, "incomplete_results": j["incomplete_results"], "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
            print(f"[search] {q}: total={total}", flush=True)
            if total > 1000:
                raise RuntimeError(f"partition {q} has {total} results (>1000); split")
        items = j.get("items", [])
        if not items:
            break
        for it in items:
            if it["id"] not in existing_ids and it["full_name"] not in existing_names:
                new_items[it["id"]] = it
        got += len(items)
        if got >= total or len(items) < 100:
            break
        page += 1
        time.sleep(2.3)
    time.sleep(2.3)

print(f"new unique items fetched: {len(new_items)}", flush=True)
new_sorted = sorted(new_items.values(), key=lambda x: (-int(x.get("stargazers_count") or 0), x["full_name"].lower()))
need = TARGET - len(existing)
assert len(new_sorted) >= need, (len(new_sorted), need)
selected = new_sorted[:need]
discarded = new_sorted[need:]

def clean_repo(item: dict, raw_rank: int) -> dict:
    lic = item.get("license") or {}
    return {
        "candidate_rank": raw_rank,
        "repo_id": item.get("id"), "node_id": item.get("node_id"), "full_name": item.get("full_name"),
        "owner": (item.get("owner") or {}).get("login"), "repo_url": item.get("html_url"), "api_url": item.get("url"),
        "stars": item.get("stargazers_count"), "forks": item.get("forks_count"), "watchers": item.get("watchers_count"),
        "open_issues": item.get("open_issues_count"), "description": item.get("description"), "language": item.get("language"),
        "topics": item.get("topics") or [], "license": lic.get("spdx_id") or lic.get("name"), "license_name": lic.get("name"),
        "created_at": item.get("created_at"), "updated_at": item.get("updated_at"), "pushed_at": item.get("pushed_at"),
        "default_branch": item.get("default_branch"), "homepage": item.get("homepage"), "size_kb": item.get("size"),
        "is_fork": item.get("fork"), "is_archived": item.get("archived"), "is_disabled": item.get("disabled"),
        "is_template": item.get("is_template"), "has_issues": item.get("has_issues"), "has_discussions": item.get("has_discussions"),
        "has_wiki": item.get("has_wiki"), "subscribers_count": item.get("subscribers_count"), "network_count": item.get("network_count"),
        "search_score": item.get("score"), "discovery_wave": 2,
    }

new_clean = [clean_repo(it, 2422 + i) for i, it in enumerate(selected)]
all_rows = existing + new_clean
assert len(all_rows) == 5000
assert len({r["full_name"] for r in all_rows}) == 5000
assert [r["candidate_rank"] for r in all_rows] == list(range(1, 5001))
assert all(a["stars"] >= b["stars"] for a, b in zip(all_rows, all_rows[1:])), "star order broken"
(MAN / "candidates_5000.json").write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")
(MAN / "candidates.json").write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")
meta = {
    "target": 5000, "existing_from_2421_pool": 2421, "new_selected": len(new_clean), "discarded_below_cutoff": len(discarded),
    "cutoff_stars": new_clean[-1]["stars"], "cutoff_full_name": new_clean[-1]["full_name"],
    "first_new": {"full_name": new_clean[0]["full_name"], "stars": new_clean[0]["stars"]},
    "discarded_top": [{"full_name": x["full_name"], "stars": x.get("stargazers_count")} for x in discarded[:5]],
    "queries": query_meta,
    "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
}
(MAN / "search_queries_5000.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in meta.items() if k != "queries"}, indent=2), flush=True)
