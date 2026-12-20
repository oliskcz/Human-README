"""Build stratified blind-evaluation packets for the expanded qualifying cohorts (ranks 1001..Q)."""
from __future__ import annotations
import json, random, textwrap, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "manifest"
DATA = ROOT / "datasets"
OUT = ROOT / "agent_outputs"

qual = json.loads((MAN / "qualifying_repositories_all.json").read_text(encoding="utf-8"))
rest = [r for r in qual if r["global_rank"] > 1000]
if not rest:
    print("No expanded qualifying repositories beyond top 1000; nothing to build.")
    sys.exit(0)
feats = {r["candidate_rank"]: r for r in (json.loads(l) for l in (DATA / "readme_features_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip())}
qual_scores = {r["candidate_rank"]: r for r in (json.loads(l) for l in (DATA / "quality_scores_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip())}
collected = {r["candidate_rank"]: r for r in (json.loads(l) for l in (DATA / "collected_readmes_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip())}

N_COHORTS = 4
n = len(rest)
bounds = [round(i * n / N_COHORTS) for i in range(N_COHORTS + 1)]
manifest = []
for ci in range(N_COHORTS):
    sub = rest[bounds[ci]:bounds[ci + 1]]
    if not sub:
        continue
    lo, hi = sub[0]["global_rank"], sub[-1]["global_rank"]
    cdir = OUT / f"expanded_cohort_{ci+1:03d}"
    cdir.mkdir(parents=True, exist_ok=True)
    sdir = cdir / "quality_samples"
    sdir.mkdir(exist_ok=True)
    ranked = sorted(sub, key=lambda r: (qual_scores[r["eligible_candidate_rank"]]["overall_weighted_score"], r["global_rank"]))
    chosen = []
    # 6 evenly spaced samples per quartile -> 24 samples
    qn = len(ranked)
    for qi in range(4):
        block = ranked[qi * qn // 4:(qi + 1) * qn // 4 if qi < 3 else qn]
        if not block:
            continue
        for j in range(6):
            idx = min(len(block) - 1, int(round((j + 0.5) * len(block) / 6 - 0.5)))
            chosen.append(block[idx]["eligible_candidate_rank"])
    chosen = sorted(set(chosen))
    rng = random.Random(20261221 + ci)
    remaining = [r["eligible_candidate_rank"] for r in sub if r["eligible_candidate_rank"] not in chosen]
    target = min(24, len(sub))
    if len(chosen) < target and remaining:
        chosen += rng.sample(remaining, target - len(chosen))
    chosen = sorted(set(chosen))[:target]
    by_cand = {r["eligible_candidate_rank"]: r for r in sub}
    inp_path = cdir / f"quality_sample_input_{ci+1:03d}.jsonl"
    auto_rows = []
    with inp_path.open("w", encoding="utf-8", newline="\n") as f:
        for rk in chosen:
            m = by_cand[rk]
            ft = feats[rk]
            col = collected[rk]
            t = col.get("readme_text", "")
            if len(t) > 9800:
                excerpt = t[:8300] + "\n\n[...MIDDLE TRUNCATED FOR SAMPLE PACKET...]\n\n" + t[-1500:]
                truncated = True
            else:
                excerpt = t
                truncated = False
            rec = {
                "global_rank": m["global_rank"], "candidate_rank": rk, "full_name": m["full_name"], "stars": m["stars"],
                "category": m["category"], "project_type": m["project_type"], "readme_filename": m.get("readme_final_filename"),
                "readme_local_path": m.get("readme_final_local_path"), "word_count": m.get("readme_word_count"),
                "heading_count": ft["heading_count"], "headings": [s["title"] for s in ft["sections"][:45]],
                "excerpt_truncated": truncated, "readme_excerpt": excerpt,
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            q = qual_scores[rk]
            auto_rows.append({"global_rank": m["global_rank"], "candidate_rank": rk, "full_name": m["full_name"],
                              "auto_overall": q["overall_weighted_score"], "auto_scores": q["scores"], "word_count": ft["word_count"],
                              "category": m["category"], "project_type": m["project_type"]})
            # readable markdown
            md = [
                f"# Expanded Sample {m['global_rank']}: {m['full_name']}", "",
                f"- Global rank: {m['global_rank']} (candidate rank {rk})", f"- Stars: {m['stars']}",
                f"- Category: {m['category']}", f"- Project type: {m['project_type']}",
                f"- README file: `{m.get('readme_final_filename')}` at `{m.get('readme_final_local_path')}`",
                f"- Word count: {ft['word_count']}; heading count: {ft['heading_count']}",
                f"- Excerpt truncated: {truncated} (read the local README file if you need the omitted middle)",
                "- Headings: " + (" | ".join(rec["headings"]) if rec["headings"] else "(none)"), "", "## README excerpt", "",
            ]
            for line in excerpt.splitlines():
                if len(line) <= 180:
                    md.append(line)
                else:
                    md.extend(textwrap.wrap(line, width=180, replace_whitespace=False, drop_whitespace=False) or [line])
            (sdir / f"rank_{m['global_rank']:04d}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (cdir / f"quality_sample_automated_{ci+1:03d}.json").write_text(json.dumps(auto_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    # cohort metadata snapshot for subagents
    cohort_meta = {
        "cohort": ci + 1, "rank_start": lo, "rank_end": hi, "n": len(sub),
        "candidate_ranks": [r["eligible_candidate_rank"] for r in sub],
        "sample_count": len(chosen),
        "mean_auto_score_all": round(sum(qual_scores[r["eligible_candidate_rank"]]["overall_weighted_score"] for r in sub) / max(1, len(sub)), 2),
        "mean_auto_score_sample": round(sum(qual_scores[rk]["overall_weighted_score"] for rk in chosen) / max(1, len(chosen)), 2),
    }
    (cdir / "cohort_manifest.json").write_text(json.dumps(cohort_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest.append({"cohort": ci + 1, "rank_start": lo, "rank_end": hi, "n": len(sub), "sample_count": len(chosen),
                     "sample_file": str(inp_path.relative_to(ROOT)).replace("\\", "/"),
                     "automated_key_file": str((cdir / f"quality_sample_automated_{ci+1:03d}.json").relative_to(ROOT)).replace("\\", "/")})
    print(f"expanded cohort {ci+1}: ranks {lo}-{hi}, n={len(sub)}, samples={len(chosen)}")
(OUT / "expanded_cohorts_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
