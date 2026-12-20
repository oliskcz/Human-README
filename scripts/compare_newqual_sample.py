"""Validate one new-qualifying cohort blind LLM file and compare with automated scores.
Usage: python scripts/compare_newqual_sample.py <cohort 1-4>
"""
from __future__ import annotations
import json, math, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "agent_outputs"
DIMS = ["clarity", "structure", "first_impression", "onboarding", "installation", "examples", "documentation", "visual_presentation", "technical_depth", "maintainability", "professionalism"]
WEIGHTS = {"clarity": 0.14, "structure": 0.11, "first_impression": 0.09, "onboarding": 0.13, "installation": 0.10, "examples": 0.10, "documentation": 0.09, "visual_presentation": 0.06, "technical_depth": 0.07, "maintainability": 0.06, "professionalism": 0.05}

def pearson(xs, ys):
    n = len(xs)
    if n < 2: return None
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs)); dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return round(num / (dx * dy), 3) if dx and dy else None

def spearman(xs, ys):
    def ranks(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); out = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]: j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1): out[o[k]] = avg
            i = j + 1
        return out
    return pearson(ranks(xs), ranks(ys))

def main():
    ci = int(sys.argv[1]); cdir = OUT / f"newqual_cohort_{ci:03d}"
    inp = [json.loads(l) for l in (cdir / f"quality_sample_input_{ci:03d}.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
    auto = {r["global_rank"]: r for r in json.loads((cdir / f"quality_sample_automated_{ci:03d}.json").read_text(encoding="utf-8"))}
    blind = json.loads((cdir / f"llm_quality_scores_{ci:03d}.json").read_text(encoding="utf-8"))
    if isinstance(blind, dict) and "evaluations" in blind: blind = blind["evaluations"]
    assert isinstance(blind, list)
    expected = {r["global_rank"]: r["full_name"] for r in inp}; got = {}
    for row in blind:
        r = int(row["global_rank"]); assert r not in got and expected.get(r) == row["full_name"], f"rank/name mismatch {r}"
        sc = row.get("scores") or {}
        for d in DIMS:
            assert d in sc and 1 <= float(sc[d]) <= 10, f"bad score at {r} {d}"
        got[r] = row
    assert set(got) == set(expected), f"rank set mismatch missing={sorted(set(expected)-set(got))} extra={sorted(set(got)-set(expected))}"
    ranks = sorted(got); dim_stats = {}
    for d in DIMS:
        llm = [float(got[r]["scores"][d]) for r in ranks]; aut = [float(auto[r]["auto_scores"][d]) for r in ranks]
        diffs = [a - b for a, b in zip(llm, aut)]
        dim_stats[d] = {"llm_mean": round(statistics.mean(llm), 2), "auto_mean": round(statistics.mean(aut), 2),
                        "mae": round(sum(abs(x) for x in diffs) / len(diffs), 2), "bias_llm_minus_auto": round(statistics.mean(diffs), 2),
                        "pearson_r": pearson(llm, aut), "spearman_rho": spearman(llm, aut)}
    llm_overall = [sum(float(got[r]["scores"][d]) * WEIGHTS[d] for d in DIMS) for r in ranks]
    llm_eq = [statistics.mean(float(got[r]["scores"][d]) for d in DIMS) for r in ranks]
    auto_overall = [float(auto[r]["auto_overall"]) for r in ranks]; diffs = [a - b for a, b in zip(llm_overall, auto_overall)]
    items = [{"global_rank": r, "candidate_rank": got[r].get("candidate_rank", auto[r].get("candidate_rank")), "full_name": got[r]["full_name"],
              "llm_weighted_overall": round(llm_overall[i], 2), "llm_equal_mean": round(llm_eq[i], 2), "auto_overall": round(auto_overall[i], 2),
              "delta_llm_minus_auto": round(diffs[i], 2), "llm_scores": {d: float(got[r]["scores"][d]) for d in DIMS}, "auto_scores": auto[r]["auto_scores"]}
             for i, r in enumerate(ranks)]
    cal = {"cohort": f"newqual_{ci}", "newqual_cohort": ci, "sample_n": len(ranks), "validation": "PASS",
           "overall": {"llm_weighted_mean": round(statistics.mean(llm_overall), 2), "llm_equal_mean": round(statistics.mean(llm_eq), 2),
                       "auto_mean": round(statistics.mean(auto_overall), 2), "mae": round(sum(abs(x) for x in diffs) / len(diffs), 2),
                       "bias_llm_minus_auto": round(statistics.mean(diffs), 2), "pearson_r": pearson(llm_overall, auto_overall), "spearman_rho": spearman(llm_overall, auto_overall)},
           "dimensions": dim_stats, "biggest_disagreements": sorted(items, key=lambda x: -abs(x["delta_llm_minus_auto"]))[:5], "items": items,
           "interpretation_note": "Independent subagent blind review of 12 samples from new qualifying ranks 1850-3871, compared with automated rubric scores."}
    (cdir / f"quality_calibration_{ci:03d}.json").write_text(json.dumps(cal, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"cohort": ci, "validation": "PASS", "overall": cal["overall"], "dimension_mae": {d: dim_stats[d]["mae"] for d in DIMS}}, indent=2))

if __name__ == "__main__":
    main()
