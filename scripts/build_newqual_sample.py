"""Build 48 blind-review packets for the new qualifying ranks 1850-3871 (4 cohorts x 12 samples)."""
from __future__ import annotations
import json, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "agent_outputs"; MAN = ROOT / "manifest"; DATA = ROOT / "datasets"
qual = json.loads((MAN / "qualifying_repositories_all.json").read_text(encoding="utf-8"))
new = [r for r in qual if r["global_rank"] >= 1850]
assert len(new) == 2022, len(new)
feats = {r["candidate_rank"]: r for r in (json.loads(l) for l in (DATA / "readme_features_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip())}
scores = {r["candidate_rank"]: r for r in (json.loads(l) for l in (DATA / "quality_scores_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip())}
N = 4
bounds = [round(i * len(new) / N) for i in range(N + 1)]
manifest = []
for ci in range(N):
    sub = new[bounds[ci]:bounds[ci + 1]]
    lo, hi = sub[0]["global_rank"], sub[-1]["global_rank"]
    cdir = OUT / f"newqual_cohort_{ci + 1:03d}"; cdir.mkdir(parents=True, exist_ok=True)
    sdir = cdir / "quality_samples"; sdir.mkdir(exist_ok=True)
    ranked = sorted(sub, key=lambda r: (scores[r["eligible_candidate_rank"]]["overall_weighted_score"], r["global_rank"]))
    n = len(ranked); chosen = []
    for qi in range(4):
        block = ranked[qi * n // 4:(qi + 1) * n // 4 if qi < 3 else n]
        for j in range(3):
            idx = min(len(block) - 1, int(round((j + 0.5) * len(block) / 3 - 0.5)))
            chosen.append(block[idx]["eligible_candidate_rank"])
    chosen = sorted(set(chosen))
    assert len(chosen) == 12, (ci, len(chosen))
    by_cand = {r["eligible_candidate_rank"]: r for r in sub}
    # Load collected metadata for paths/text via manifest/candidates_final_all.json
    meta_all = {r["candidate_rank"]: r for r in json.loads((MAN / "candidates_final_all.json").read_text(encoding="utf-8"))}
    auto_rows = []
    with (cdir / f"quality_sample_input_{ci + 1:03d}.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for rk in chosen:
            m = by_cand[rk]; ft = feats[rk]; q = scores[rk]; meta = meta_all[rk]
            p = ROOT / meta["readme_final_local_path"]
            t = p.read_bytes().decode("utf-8", errors="replace")
            truncated = len(t) > 9800
            excerpt = (t[:8300] + "\n\n[...MIDDLE TRUNCATED FOR SAMPLE PACKET...]\n\n" + t[-1500:]) if truncated else t
            rec = {"global_rank": m["global_rank"], "candidate_rank": rk, "full_name": m["full_name"], "stars": m["stars"],
                   "category": m["category"], "project_type": m["project_type"], "readme_filename": meta.get("readme_final_filename"),
                   "readme_local_path": meta.get("readme_final_local_path"), "word_count": ft["word_count"], "heading_count": ft["heading_count"],
                   "headings": [s["title"] for s in ft["sections"][:45]], "excerpt_truncated": truncated, "readme_excerpt": excerpt}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            auto_rows.append({"global_rank": m["global_rank"], "candidate_rank": rk, "full_name": m["full_name"], "auto_overall": q["overall_weighted_score"],
                              "auto_scores": q["scores"], "word_count": ft["word_count"], "category": m["category"], "project_type": m["project_type"]})
            md = [f"# New-Qualifying Sample {m['global_rank']}: {m['full_name']}", "", f"- Global rank: {m['global_rank']} (candidate rank {rk})",
                  f"- Stars: {m['stars']}", f"- Category: {m['category']}", f"- Project type: {m['project_type']}",
                  f"- README file: `{meta.get('readme_final_filename')}` at `{meta.get('readme_final_local_path')}`",
                  f"- Word count: {ft['word_count']}; heading count: {ft['heading_count']}", f"- Excerpt truncated: {truncated}", "- Headings: " + (" | ".join(rec["headings"]) or "(none)"), "", "## README excerpt", ""]
            for line in excerpt.splitlines():
                md.extend(textwrap.wrap(line, width=180, replace_whitespace=False, drop_whitespace=False) if len(line) > 180 else [line])
            (sdir / f"rank_{m['global_rank']:04d}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (cdir / f"quality_sample_automated_{ci + 1:03d}.json").write_text(json.dumps(auto_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    (cdir / "cohort_manifest.json").write_text(json.dumps({"cohort": ci + 1, "rank_start": lo, "rank_end": hi, "n": len(sub), "sample_count": 12,
        "candidate_ranks": [r["eligible_candidate_rank"] for r in sub], "mean_auto_score_all": round(sum(scores[r["eligible_candidate_rank"]]["overall_weighted_score"] for r in sub) / len(sub), 2)}, indent=2), encoding="utf-8")
    manifest.append({"cohort": ci + 1, "rank_start": lo, "rank_end": hi, "n": len(sub), "sample_count": 12})
    print(f"new-qual cohort {ci+1}: ranks {lo}-{hi}, n={len(sub)}, samples=12")
(OUT / "newqual_cohorts_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
