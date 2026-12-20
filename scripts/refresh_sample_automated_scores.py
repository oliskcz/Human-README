"""Refresh automated comparison scores for existing blind LLM sample ranks."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent_outputs"
qual = {r["global_rank"]: r for r in (json.loads(l) for l in (ROOT / "datasets" / "quality_scores.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
meta = {r["global_rank"]: r for r in json.loads((ROOT / "manifest" / "repositories_final.json").read_text(encoding="utf-8"))}
for ci in range(1, 5):
    cdir = OUT / f"cohort_{ci:03d}"
    inp_path = cdir / f"quality_sample_input_{ci:03d}.jsonl"
    ranks = [json.loads(l)["global_rank"] for l in inp_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = []
    for r in ranks:
        q = qual[r]; m = meta[r]
        rows.append({
            "global_rank": r, "full_name": m["full_name"],
            "auto_overall": q["overall_weighted_score"], "auto_scores": q["scores"],
            "word_count": q["word_count"], "category": q["category"], "project_type": q["project_type"],
        })
    (cdir / f"quality_sample_automated_{ci:03d}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(ci, len(rows))
