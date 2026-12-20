"""Merge eligibility decisions for all 5,000 candidates and build expanded manifests."""
from __future__ import annotations
import csv, json, shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"; AUDIT = ROOT / "agent_outputs" / "audit"; DATA = ROOT / "datasets"

for name in ["eligibility_decisions_all.json", "eligibility_summary_all.json", "qualifying_repositories_all.json", "all_candidates_analyzed.json"]:
    p = MAN / name
    b = MAN / name.replace(".json", "_2421.json")
    if p.exists() and not b.exists():
        shutil.copy2(p, b)

cands = json.loads((MAN / "candidates.json").read_text(encoding="utf-8"))
assert len(cands) == 5000, len(cands)
by_rank = {c["candidate_rank"]: c for c in cands}

decisions = []
for ci in range(1, 9):
    decisions.extend(json.loads((AUDIT / f"eligibility_decisions_cohort_{ci:03d}.json").read_text(encoding="utf-8")))
for ci in range(1, 5):
    decisions.extend(json.loads((AUDIT / f"eligibility_decisions_5000_cohort_{ci:03d}.json").read_text(encoding="utf-8")))
decisions.sort(key=lambda d: d["rank"])
assert len(decisions) == 5000, len(decisions)
assert [d["rank"] for d in decisions] == list(range(1, 5001))
for d in decisions:
    assert d["full_name"] == by_rank[d["rank"]]["full_name"], (d["rank"], d["full_name"])
    assert d["decision"] in ("include", "exclude"), d["rank"]
    if d["decision"] == "include":
        assert d["exclusion_reason"] is None and d.get("category") and d.get("project_type"), d["rank"]
    else:
        assert d["category"] is None and d["project_type"] is None and d.get("exclusion_reason"), d["rank"]

# Load documented overrides
OVERRIDES = {}
ov_top_path = ROOT / "datasets" / "eligibility_overrides.json"
if ov_top_path.exists():
    for item in json.loads(ov_top_path.read_text(encoding="utf-8")):
        OVERRIDES[item["full_name"]] = item["final"]
for fn in ["eligibility_overrides_expanded.json", "eligibility_overrides_5000.json"]:
    p = DATA / fn
    if p.exists():
        extra = json.loads(p.read_text(encoding="utf-8"))
        OVERRIDES.update(extra)

by_name_dec = {d["full_name"]: d for d in decisions}
override_log = []
for full, ov in OVERRIDES.items():
    assert full in by_name_dec, f"override for unknown repo {full}"
    old = by_name_dec[full]
    merged = dict(old)
    merged.update(ov)
    by_name_dec[full] = merged
    override_log.append({"full_name": full, "candidate_rank": merged["rank"], "changed": any(old.get(k) != v for k, v in ov.items()),
                         "previous": {k: old.get(k) for k in ("decision", "category", "project_type", "exclusion_reason", "confidence", "evidence")}, "final": ov})
decisions = [by_name_dec[by_rank[r]["full_name"]] for r in range(1, 5001)]
for d in decisions:
    d["candidate_rank"] = d["rank"]
(MAN / "eligibility_decisions_all.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=2), encoding="utf-8")
(DATA / "eligibility_overrides_all.json").write_text(json.dumps(override_log, ensure_ascii=False, indent=2), encoding="utf-8")

final_meta = {r["candidate_rank"]: r for r in json.loads((MAN / "candidates_final_all.json").read_text(encoding="utf-8"))}
assert len(final_meta) == 5000

qual = []
for d in decisions:
    if d["decision"] != "include":
        continue
    rk = d["rank"]
    c = dict(final_meta[rk])
    c.update({"eligible_candidate_rank": rk, "category": d["category"], "project_type": d["project_type"],
              "eligibility_confidence": d["confidence"], "eligibility_evidence": d["evidence"],
              "eligibility_decision_source": "coordinator_override" if c["full_name"] in OVERRIDES else "subagent_audit"})
    qual.append(c)
qual.sort(key=lambda x: (-x["stars"], x["eligible_candidate_rank"]))
for i, c in enumerate(qual, start=1):
    c["global_rank"] = i
(MAN / "qualifying_repositories_all.json").write_text(json.dumps(qual, ensure_ascii=False, indent=2), encoding="utf-8")

qrank_by_cand = {r["eligible_candidate_rank"]: r["global_rank"] for r in qual}
all_rows = []
for d in decisions:
    rk = d["rank"]
    c = dict(final_meta[rk])
    c.update({"eligibility_decision": d["decision"], "category": d["category"], "project_type": d["project_type"],
              "exclusion_reason": d["exclusion_reason"], "eligibility_confidence": d["confidence"], "eligibility_evidence": d["evidence"],
              "global_rank": qrank_by_cand.get(rk)})
    all_rows.append(c)
(MAN / "all_candidates_analyzed.json").write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")

# Verify previous qualifying ranks 1..1849 unchanged
old_q_path = MAN / "qualifying_repositories_all_2421.json"
if old_q_path.exists():
    old_q = json.loads(old_q_path.read_text(encoding="utf-8"))
    old_names = [r["full_name"] for r in old_q]
    new_names = [r["full_name"] for r in qual[:len(old_q)]]
    if old_names == new_names:
        print(f"Existing qualifying ranking preserved for first {len(old_q)} rows.")
    else:
        print("WARNING: existing qualifying order changed; first mismatch:", next((i for i, (a, b) in enumerate(zip(old_names, new_names)) if a != b), None))

summary = {
    "candidate_pool_size": 5000,
    "qualifying_repositories": len(qual),
    "excluded_repositories": sum(1 for d in decisions if d["decision"] == "exclude"),
    "candidates_with_readme": sum(1 for r in all_rows if r.get("collection_status") == "ok"),
    "candidates_missing_readme": sum(1 for r in all_rows if r.get("collection_status") == "missing_readme"),
    "exclusion_reasons": dict(Counter(d["exclusion_reason"] for d in decisions if d["decision"] == "exclude")),
    "qualifying_categories": dict(Counter(d["category"] for d in decisions if d["decision"] == "include")),
    "qualifying_project_types": dict(Counter(d["project_type"] for d in decisions if d["decision"] == "include")),
    "rank_1000_candidate_rank": qual[999]["eligible_candidate_rank"],
    "rank_1000_full_name": qual[999]["full_name"],
    "rank_1000_stars": qual[999]["stars"],
    "rank_1001_full_name": qual[1000]["full_name"],
    "rank_1001_stars": qual[1000]["stars"],
    "rank_1849_full_name": qual[1848]["full_name"],
    "rank_1850_full_name": qual[1849]["full_name"] if len(qual) > 1849 else None,
    "rank_last_full_name": qual[-1]["full_name"],
    "rank_last_stars": qual[-1]["stars"],
    "rank_last_candidate_rank": qual[-1]["eligible_candidate_rank"],
    "overrides_applied": len([x for x in override_log if x["changed"]]),
    "low_confidence_includes": sum(1 for d in decisions if d["decision"] == "include" and d["confidence"] == "low"),
    "low_confidence_excludes": sum(1 for d in decisions if d["decision"] == "exclude" and d["confidence"] == "low"),
    "missing_readme_repos": [{"candidate_rank": r["candidate_rank"], "full_name": r["full_name"], "stars": r["stars"]} for r in all_rows if r.get("collection_status") != "ok"],
}
(MAN / "eligibility_summary_all.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

with (MAN / "eligibility_decisions_all.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["candidate_rank", "full_name", "decision", "category", "project_type", "exclusion_reason", "confidence", "evidence"], extrasaction="ignore")
    w.writeheader()
    for d in decisions:
        w.writerow({"candidate_rank": d["rank"], **{k: d.get(k) for k in ["full_name", "decision", "category", "project_type", "exclusion_reason", "confidence", "evidence"]}})
q_fields = ["global_rank", "eligible_candidate_rank", "full_name", "owner", "repo_url", "stars", "forks", "description", "language", "category", "project_type", "created_at", "updated_at", "pushed_at", "default_branch", "is_archived", "license", "readme_filename", "readme_char_count", "readme_word_count", "collection_status", "latest_commit_sha"]
with (MAN / "qualifying_repositories_all.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=q_fields, extrasaction="ignore")
    w.writeheader()
    for r in qual:
        row = dict(r); row["description"] = (row.get("description") or "").replace("\n", " ")[:500]; w.writerow(row)

print(json.dumps({k: v for k, v in summary.items() if k not in ("missing_readme_repos",)}, indent=2))
print("Top 12 qualifying:", [(r["global_rank"], r["full_name"], r["stars"]) for r in qual[:12]])
print("Ranks 1845-1855:", [(r["global_rank"], r["full_name"], r["stars"]) for r in qual[1844:1855]])
print("Last 5:", [(r["global_rank"], r["full_name"], r["stars"]) for r in qual[-5:]])
