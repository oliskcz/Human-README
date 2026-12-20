"""Score every available candidate README (all 2,420) with the 11-dimension rubric."""
from __future__ import annotations

import json, statistics, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from evaluate_quality import score_one, DIM_WEIGHTS, RUBRIC  # noqa: E402

DATA = ROOT / "datasets"
AN = ROOT / "analysis"
feats = [json.loads(l) for l in (DATA / "readme_features_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
meta = {r["candidate_rank"]: r for r in json.loads((ROOT / "manifest" / "all_candidates_analyzed.json").read_text(encoding="utf-8"))}
assert len(feats) in (2421, 5000), len(feats)

rows = []
skipped = []
for r in feats:
    rk = r["candidate_rank"]
    m = meta[rk]
    if not r.get("readme_available"):
        skipped.append({"candidate_rank": rk, "full_name": r["full_name"], "reason": "README unavailable"})
        continue
    # Attach resolved project_type/category for context-aware scoring
    r = dict(r)
    r["category"] = m.get("category")
    r["project_type"] = m.get("project_type")
    q = score_one(r, m)
    q["candidate_rank"] = rk
    q["global_rank"] = r.get("global_rank")
    q["eligibility_decision"] = m.get("eligibility_decision")
    q["eligible"] = m.get("eligibility_decision") == "include"
    q["project_type"] = m.get("project_type")
    q["category"] = m.get("category")
    rows.append(q)
rows.sort(key=lambda x: x["candidate_rank"])
with (DATA / "quality_scores_all.jsonl").open("w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

def summarize(subset, label):
    if not subset:
        return {"label": label, "n": 0}
    ov = [r["overall_weighted_score"] for r in subset]
    dims = list(DIM_WEIGHTS.keys())
    return {
        "label": label,
        "n": len(subset),
        "overall": {"mean": round(statistics.mean(ov), 2), "median": round(statistics.median(ov), 2),
                    "stdev": round(statistics.pstdev(ov), 2), "min": min(ov), "max": max(ov)},
        "dimension_means": {d: round(statistics.mean(r["scores"][d] for r in subset), 2) for d in dims},
        "stub_readmes": sum(1 for r in subset if r["is_stub_readme"]),
    }

summary = {
    "n_candidates": len(feats),
    "n_readmes_scored": len(rows),
    "skipped": skipped,
    "all_available_readmes": summarize(rows, "all_candidate_pool_with_readme"),
    "qualifying": summarize([r for r in rows if r["eligible"]], "all_qualifying_with_readme"),
    "top_1000_qualifying": summarize([r for r in rows if r["eligible"] and r.get("global_rank") and r["global_rank"] <= 1000], "top_1000_qualifying"),
    "excluded_from_qualifying": summarize([r for r in rows if not r["eligible"]], "excluded_nonqualifying"),
    "rubric": RUBRIC,
}
(AN / "quality_scores_all_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: summary[k] for k in ("n_candidates", "n_readmes_scored", "all_available_readmes", "qualifying", "top_1000_qualifying", "excluded_from_qualifying")}, ensure_ascii=False, indent=2))
