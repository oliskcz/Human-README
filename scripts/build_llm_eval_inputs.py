"""Build stratified blind quality-evaluation packets for the four cohort subagents."""
from __future__ import annotations
import json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datasets"
OUT = ROOT / "agent_outputs"
feats = {r["global_rank"]: r for r in (json.loads(l) for l in (DATA / "readme_features.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
qual = {r["global_rank"]: r for r in (json.loads(l) for l in (DATA / "quality_scores.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
meta = {r["global_rank"]: r for r in json.loads((ROOT / "manifest" / "repositories_final.json").read_text(encoding="utf-8"))}
collected = {r["global_rank"]: r for r in (json.loads(l) for l in (DATA / "collected_readmes.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}

manifest = []
for ci in range(4):
    lo = ci * 250 + 1
    hi = lo + 249
    ranks = list(range(lo, hi + 1))
    sorted_by_q = sorted(ranks, key=lambda r: (qual[r]["overall_weighted_score"], r))
    n = len(sorted_by_q)
    qsize = n // 4
    chosen = []
    for qi in range(4):
        block = sorted_by_q[qi * qsize: (qi + 1) * qsize if qi < 3 else n]
        for j in range(6):
            idx = min(len(block) - 1, int(round((j + 0.5) * len(block) / 6 - 0.5)))
            chosen.append(block[idx])
    chosen = sorted(set(chosen))
    rng = random.Random(20261220 + ci)
    remaining = [r for r in ranks if r not in chosen]
    extra = rng.sample(remaining, 30 - len(chosen))
    sample = sorted(set(chosen + extra))
    assert len(sample) == 30, (ci, len(sample))

    out_dir = OUT / f"cohort_{ci+1:03d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    inp_path = out_dir / f"quality_sample_input_{ci+1:03d}.jsonl"
    auto_rows = []
    with inp_path.open("w", encoding="utf-8", newline="\n") as f:
        for r in sample:
            m = meta[r]
            q = qual[r]
            ft = feats[r]
            t = collected[r]["readme_text"]
            if len(t) > 9800:
                excerpt = t[:8300] + "\n\n[...MIDDLE TRUNCATED FOR SAMPLE PACKET...]\n\n" + t[-1500:]
                truncated = True
            else:
                excerpt = t
                truncated = False
            rec = {
                "global_rank": r,
                "full_name": m["full_name"],
                "stars": m["stars"],
                "category": m["category"],
                "project_type": m["project_type"],
                "readme_filename": m["readme_final_filename"],
                "readme_local_path": m["readme_final_local_path"],
                "word_count": m["readme_word_count"],
                "heading_count": ft["heading_count"],
                "headings": [s["title"] for s in ft["sections"][:45]],
                "excerpt_truncated": truncated,
                "readme_excerpt": excerpt,
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            auto_rows.append({
                "global_rank": r, "full_name": m["full_name"],
                "auto_overall": q["overall_weighted_score"], "auto_scores": q["scores"],
                "word_count": m["readme_word_count"], "category": m["category"], "project_type": m["project_type"],
            })
    (out_dir / f"quality_sample_automated_{ci+1:03d}.json").write_text(json.dumps(auto_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest.append({"cohort": ci + 1, "rank_start": lo, "rank_end": hi, "sample_count": len(sample), "sample_file": str(inp_path.relative_to(ROOT)).replace("\\", "/"), "automated_key_file": str((out_dir / f"quality_sample_automated_{ci+1:03d}.json").relative_to(ROOT)).replace("\\", "/")})
    print(f"cohort {ci+1}: {len(sample)} sample ranks min={min(sample)} max={max(sample)} mean_auto={round(sum(qual[r]['overall_weighted_score'] for r in sample)/len(sample),2)}")
(OUT / "llm_eval_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
