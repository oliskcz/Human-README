"""Generate charts for the expanded README research report."""
from __future__ import annotations

import json, math, statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
AN = ROOT / "analysis"
DATA = ROOT / "datasets"
OUT = ROOT / "docs" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "font.size": 10, "axes.titlesize": 12,
    "axes.titleweight": "bold", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "figure.facecolor": "white",
})
PALETTE = {"blue": "#2563eb", "teal": "#0d9488", "amber": "#d97706", "slate": "#475569", "red": "#dc2626", "purple": "#7c3aed", "light": "#93c5fd"}

sa = json.loads((AN / "structural_analysis.json").read_text(encoding="utf-8"))
qa = json.loads((AN / "quality_scores.json").read_text(encoding="utf-8"))
ca = json.loads((AN / "category_analysis.json").read_text(encoding="utf-8"))
sc = json.loads((AN / "scope_comparison.json").read_text(encoding="utf-8"))
pool = sc["candidate_pool"]

feats_all = [json.loads(l) for l in (DATA / "readme_features_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
qual_feats = [r for r in feats_all if r.get("readme_available") and r.get("global_rank")]
top_feats = [r for r in qual_feats if r["global_rank"] <= 1000]
rest_feats = [r for r in qual_feats if r["global_rank"] > 1000]
q_all = [json.loads(l) for l in (DATA / "quality_scores_all.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]

# 1. Pool funnel
fig, ax = plt.subplots(figsize=(8, 4.2))
labels = ["Candidates discovered", "READMEs collected", "Qualifying technical", "Top-1,000 benchmark", "Excluded (non-qualifying)"]
vals = [pool["candidates"], pool["available_readmes"], pool["qualifying"], 1000, pool["excluded_nonqualifying"]]
colors = [PALETTE["slate"], PALETTE["blue"], PALETTE["teal"], PALETTE["purple"], "#94a3b8"]
y = np.arange(len(labels))[::-1]
bars = ax.barh(y, vals, color=colors)
ax.set_yticks(y); ax.set_yticklabels(labels)
ax.set_xlabel("Repositories")
ax.set_title("Repository Candidate Pool and Analysis Scopes")
for b, v in zip(bars, vals):
    ax.text(v + max(vals) * 0.01, b.get_y() + b.get_height() / 2, f"{v:,}", va="center", fontsize=9)
ax.set_xlim(0, max(vals) * 1.12)
fig.tight_layout(); fig.savefig(OUT / "01_pool_funnel.png"); plt.close(fig)

# 2. README length distribution (log10 words)
fig, ax = plt.subplots(figsize=(8, 4.5))
maxv = 6.0
bins = np.linspace(0, maxv, 36)
for data, label, color, alpha in [(rest_feats, f"Qualifying ranks 1001+ (n={len(rest_feats)})", PALETTE["amber"], 0.55), (top_feats, f"Top 1,000 (n={len(top_feats)})", PALETTE["blue"], 0.55)]:
    if data:
        x = np.log10([max(1, r["word_count"]) for r in data])
        ax.hist(x, bins=bins, density=True, histtype="stepfilled", alpha=alpha, color=color, label=label)
ax.set_xlabel("README length (log10 of adjusted word count)")
ax.set_ylabel("Density")
ax.set_title("README Length Distribution by Qualifying Scope")
ax.set_xticks(range(0, 7)); ax.set_xticklabels(["1", "10", "100", "1k", "10k", "100k", "1M"])
med_all = statistics.median([r["word_count"] for r in qual_feats])
ax.axvline(math.log10(max(1, med_all)), color=PALETTE["slate"], ls="--", lw=1.2)
ax.text(math.log10(max(1, med_all)) + 0.08, ax.get_ylim()[1] * 0.9, f"median = {med_all:,.0f} words", fontsize=8, color=PALETTE["slate"])
ax.legend(fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(OUT / "02_readme_length_distribution.png"); plt.close(fig)

# 3. Section frequency
top_secs = sa["sections"]["ranked_any_heading"][:15][::-1]
fig, ax = plt.subplots(figsize=(8.5, 5.4))
names = [x["category"].replace("_", " ") for x in top_secs]
vals = [x["percent_docs_any_heading"] for x in top_secs]
bars = ax.barh(names, vals, color=PALETTE["teal"])
ax.set_xlabel("% of qualifying READMEs with at least one matching heading")
ax.set_title("Most Frequent README Sections (qualifying repositories)")
for b, x in zip(bars, top_secs):
    ax.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}% (n={x['docs_with_any_heading']:,})", va="center", fontsize=8)
ax.set_xlim(0, max(vals) * 1.22)
fig.tight_layout(); fig.savefig(OUT / "03_section_frequency.png"); plt.close(fig)

# 4. Section ordering (median relative position)
order = sa["sections"]["ordering_evidence"]
sel = ["about", "features", "installation", "quickstart", "usage", "examples", "configuration", "api", "cli", "architecture", "documentation", "contributing", "development", "testing", "license", "acknowledgements", "sponsors"]
rows = [(k, order[k]) for k in sel if k in order and order[k]["n"] >= 25]
rows.sort(key=lambda kv: kv[1]["median_relative_position"])
fig, ax = plt.subplots(figsize=(8.2, 5.6))
names = [k.replace("_", " ") for k, v in rows]
vals = [v["median_relative_position"] for k, v in rows]
ax.barh(names, vals, color=PALETTE["purple"], alpha=0.85)
ax.set_xlabel("Median relative position among top-level sections (0 = first, 1 = last)")
ax.set_title("Typical Placement of README Sections")
for i, (k, v) in enumerate(rows):
    ax.text(vals[i] + 0.012, i, f"n={v['n']}", va="center", fontsize=8)
ax.set_xlim(0, 1.12)
fig.tight_layout(); fig.savefig(OUT / "04_section_ordering.png"); plt.close(fig)

# 5. Quality distribution + dimension means
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1, 1.15]})
scores = [x["overall_weighted_score"] for x in qa["scores"]]
axes[0].hist(scores, bins=np.arange(1, 10.5, 0.5), color=PALETTE["blue"], edgecolor="white")
axes[0].axvline(statistics.mean(scores), color=PALETTE["red"], ls="--", lw=1.2)
axes[0].axvline(statistics.median(scores), color=PALETTE["amber"], ls=":", lw=1.5)
axes[0].set_xlabel("Overall weighted quality score (1-10)")
axes[0].set_ylabel("READMEs")
axes[0].set_title("Quality Score Distribution")
axes[0].text(statistics.mean(scores) + 0.1, axes[0].get_ylim()[1] * 0.9, f"mean {statistics.mean(scores):.2f}\nmedian {statistics.median(scores):.2f}", fontsize=8)
dims = list(qa["dimension_stats"].keys())
means = [qa["dimension_stats"][d]["mean"] for d in dims]
d_sorted = sorted(zip(dims, means), key=lambda kv: kv[1])
axes[1].barh([d.replace("_", " ") for d, _ in d_sorted], [v for _, v in d_sorted], color=PALETTE["teal"])
axes[1].set_xlim(0, 10)
axes[1].set_xlabel("Mean dimension score (1-10)")
axes[1].set_title("Dimension Means (qualifying READMEs)")
for i, (_, v) in enumerate(d_sorted):
    axes[1].text(v + 0.12, i, f"{v:.2f}", va="center", fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "05_quality_distribution.png"); plt.close(fig)

# 6. Category quality & counts
cats = [c for c in ca["by_category"] if c["n"] >= 10]
cats_sorted = sorted(cats, key=lambda c: c["quality_mean"])
fig, ax = plt.subplots(figsize=(9, max(4.8, 0.36 * len(cats_sorted) + 1.5)))
names = [c["category"].replace("_", " ") for c in cats_sorted]
vals = [c["quality_mean"] for c in cats_sorted]
bars = ax.barh(names, vals, color=PALETTE["blue"], alpha=0.85)
ax.set_xlim(0, 10)
ax.set_xlabel("Mean overall quality score (1-10)")
ax.set_title("README Quality by Project Category (categories with n >= 10)")
for b, c in zip(bars, cats_sorted):
    ax.text(b.get_width() + 0.1, b.get_y() + b.get_height() / 2, f"{c['quality_mean']:.2f} (n={c['n']})", va="center", fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "06_category_quality.png"); plt.close(fig)

# 7. Element prevalence
elements = [
    ("has_badges", "Badges"), ("has_toc", "Table of contents"), ("has_screenshots", "Screenshots/preview images"),
    ("has_gif", "GIF demonstration"), ("has_tables", "Tables"), ("has_collapsible", "Collapsible (<details>)"),
    ("has_external_docs", "Docs link/section"), ("has_license_info", "License info"), ("has_contributing_info", "Contributing info"),
    ("has_security_info", "Security info"), ("has_install_section", "Installation section"), ("has_package_manager_install", "Package-manager install"),
    ("has_install_command", "Install command"), ("has_quickstart_section", "Quick start section"), ("has_minimal_example", "Minimal example"),
    ("has_architecture_diagram", "Architecture/diagram"), ("has_demo", "Demo or visual"), ("has_video", "Video link"),
    ("has_citation_info", "Citation info"), ("has_roadmap_section", "Roadmap section"), ("has_header_badge_wall", "Header badge wall (>=8)"),
]
rows = [(label, sa["elements"][key]["percent"], sa["elements"][key]["count"]) for key, label in elements]
rows.sort(key=lambda x: x[1])
fig, ax = plt.subplots(figsize=(9, 6.4))
ax.barh([r[0] for r in rows], [r[1] for r in rows], color=[PALETTE["red"] if r[0].startswith("Header badge") else PALETTE["teal"] for r in rows])
ax.set_xlabel("% of qualifying READMEs")
ax.set_title("Prevalence of README Elements")
for i, r in enumerate(rows):
    ax.text(r[1] + 0.8, i, f"{r[1]:.1f}%", va="center", fontsize=8)
ax.set_xlim(0, 100)
fig.tight_layout(); fig.savefig(OUT / "07_element_prevalence.png"); plt.close(fig)

# 8. Length vs quality
fig, ax = plt.subplots(figsize=(8, 4.8))
x = [max(1, r["word_count"]) for r in qual_feats]
y = [x_["overall_weighted_score"] for x_ in qa["scores"]]
ax.scatter(x, y, s=10, alpha=0.35, color=PALETTE["blue"], edgecolors="none")
ax.set_xscale("log")
ax.set_xlabel("README word count (CJK-adjusted, log scale)")
ax.set_ylabel("Overall weighted quality score (1-10)")
ax.set_title("README Length vs Quality Score")
corr = qa["correlations"]
ax.text(0.015, 0.975, f"Pearson r = {corr['words_vs_overall']:.3f}   Spearman rho = {corr['words_vs_overall_spearman']:.3f}\nStars vs quality r = {corr['stars_vs_overall']:.3f}", transform=ax.transAxes, va="top", fontsize=8, bbox=dict(boxstyle="round", fc="white", ec="#cbd5e1"))
fig.tight_layout(); fig.savefig(OUT / "08_length_vs_quality.png"); plt.close(fig)

# 9. LLM calibration scatter
cal_files = sorted((ROOT / "agent_outputs").glob("cohort_*/quality_calibration_*.json")) + sorted((ROOT / "agent_outputs").glob("expanded_cohort_*/quality_calibration_*.json")) + sorted((ROOT / "agent_outputs").glob("newqual_cohort_*/quality_calibration_*.json"))
items = []
for p in cal_files:
    try:
        items.extend(json.loads(p.read_text(encoding="utf-8")).get("items", []))
    except Exception:
        pass
if items:
    fig, ax = plt.subplots(figsize=(6.6, 5.6))
    ax.scatter([i["auto_overall"] for i in items], [i["llm_weighted_overall"] for i in items], s=22, alpha=0.6, color=PALETTE["purple"], edgecolors="white", linewidths=0.4)
    ax.plot([1, 10], [1, 10], color=PALETTE["slate"], ls="--", lw=1)
    ax.set_xlim(1, 10); ax.set_ylim(1, 10)
    ax.set_xlabel("Automated rubric score")
    ax.set_ylabel("Independent LLM blind score")
    ax.set_title(f"Automated vs Independent LLM Quality Scores (n={len(items)})")
    pooled = qa["calibration"]["pooled"]
    if pooled:
        ax.text(0.03, 0.97, f"Pearson r = {pooled['pearson_r']:.3f}\nSpearman rho = {pooled['spearman_rho']:.3f}\nMAE = {pooled['mae']:.2f}\nBias (LLM - auto) = {pooled['bias_llm_minus_auto']:.2f}", transform=ax.transAxes, va="top", fontsize=8, bbox=dict(boxstyle="round", fc="white", ec="#cbd5e1"))
    fig.tight_layout(); fig.savefig(OUT / "09_llm_calibration.png"); plt.close(fig)

# 10. Category distribution
fig, ax = plt.subplots(figsize=(8.6, max(4.6, 0.34 * len(ca["by_category"]) + 1.5)))
cats_sorted = sorted(ca["by_category"], key=lambda c: c["n"])
names = [c["category"].replace("_", " ") for c in cats_sorted]
vals = [c["n"] for c in cats_sorted]
bars = ax.barh(names, vals, color=PALETTE["slate"], alpha=0.85)
ax.set_xlabel("Qualifying repositories")
ax.set_title("Qualifying Repositories by Project Category")
for b, c in zip(bars, cats_sorted):
    ax.text(b.get_width() + max(vals) * 0.01, b.get_y() + b.get_height() / 2, f"{c['n']} ({c['percent']:.1f}%)", va="center", fontsize=8)
ax.set_xlim(0, max(vals) * 1.25)
fig.tight_layout(); fig.savefig(OUT / "10_category_distribution.png"); plt.close(fig)

# 11. Primary language distribution
langs = ca["primary_language_distribution"][:15][::-1]
fig, ax = plt.subplots(figsize=(8, 5.2))
bars = ax.barh([l["language"] for l in langs], [l["count"] for l in langs], color=PALETTE["teal"])
ax.set_xlabel("Qualifying repositories (primary language)")
ax.set_title("Primary Programming Language Distribution (top 15)")
for b, l in zip(bars, langs):
    ax.text(b.get_width() + max(x["count"] for x in langs) * 0.01, b.get_y() + b.get_height() / 2, f"{l['count']} ({l['percent']:.1f}%)", va="center", fontsize=8)
ax.set_xlim(0, max(l["count"] for l in langs) * 1.25)
fig.tight_layout(); fig.savefig(OUT / "11_language_distribution.png"); plt.close(fig)

print("charts written to", OUT)
for p in sorted(OUT.glob("*.png")):
    print(" ", p.name, p.stat().st_size)
