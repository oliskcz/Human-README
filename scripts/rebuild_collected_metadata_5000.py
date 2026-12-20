import json
from pathlib import Path

ROOT = Path(r"C:\Users\olisk\Documents\github_research")
DATA = ROOT / "datasets"; MAN = ROOT / "manifest"
old = [json.loads(l) for l in (DATA / "collected_readmes_all_2421.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
assert len(old) == 2421
old_meta = []
for r in old:
    r = dict(r); r.pop("readme_text", None); r.pop("traceback_tail", None)
    old_meta.append(r)
new_meta = []
missing_meta = []
for rk in range(2422, 5001):
    p = ROOT / "raw_readmes" / "all_candidates" / f"rank_{rk:04d}" / "meta.json"
    if p.exists():
        m = json.loads(p.read_text(encoding="utf-8"))
        m.pop("readme_text", None); m.pop("traceback_tail", None)
        new_meta.append(m)
    else:
        missing_meta.append(rk)
print("old", len(old_meta), "new", len(new_meta), "missing meta", len(missing_meta), missing_meta[:10])
all_rows = sorted(old_meta + new_meta, key=lambda x: x["candidate_rank"])
assert len(all_rows) == 5000 and [r["candidate_rank"] for r in all_rows] == list(range(1, 5001))
out = DATA / "collected_readmes_all.jsonl"
with out.open("w", encoding="utf-8", newline="\n") as f:
    for r in all_rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("wrote", out, out.stat().st_size)
# verify readable
with out.open("r", encoding="utf-8") as f:
    line = f.readline()
print("read ok, first line chars", len(line))
ok = sum(1 for r in all_rows if r.get("collection_status") == "ok")
miss = [r["full_name"] for r in all_rows if r.get("collection_status") != "ok"]
print("ok", ok, "missing", len(miss), miss)
