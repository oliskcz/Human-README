# Data notes

This folder has the aggregate outputs from the README research. It is enough to check the numbers in the reports without downloading the raw README corpus.

## Scopes

| Scope | Repositories |
|---|---:|
| Discovered superset (>11,000 stars) | 5,260 |
| Candidate pool retained (top 5,000 by stars; cutoff 11,416) | 5,000 |
| READMEs collected | 4,997 |
| Qualifying technical repositories | 3,871 |
| Top-1,000 benchmark | 1,000 |

Three candidates had no README (HTTP 404) and all three were excluded as non-qualifying, so every qualifying repository has a README.

## Files

- `structural_analysis.json` — qualifying-scope structure and section statistics, plus comparisons.
- `structural_analysis_top1000.json` — top-1,000 benchmark.
- `structural_analysis_all_candidates.json` — all 4,997 collected READMEs.
- `structural_analysis_excluded.json` — excluded non-qualifying READMEs.
- `category_analysis.json` and `category_analysis_top1000.json` — category, project-type, correlation, length/badge, and high-vs-low quality comparisons.
- `scope_comparison.json` — headline quality/length comparisons across scopes.
- `quality_rubric.json` — 11 dimensions, 1/5/10 anchors, component weights, overall weights, calibration exponents.
- `quality_scores_all_summary.json` — aggregate quality summaries across scopes.
- `eligibility_summary.json` — candidate/qualifying/exclusion counts and category totals.
- `eligibility_decisions_all.csv` — every candidate's eligibility decision, category/project type or exclusion reason, confidence, and evidence.
- `eligibility_overrides.json` — coordinator overrides with prior/final values and evidence.
- `qualifying_repositories.csv` — qualifying repositories with rank, stars, language, category, project type, and README metadata.
- `section_frequencies.csv` — section prevalence and ordering summary.
- `search_queries_wave1.json`, `search_queries_5000.json` — GitHub Search partition counts and cutoff details.
- `collection_log.json`, `collection_errors.json` — collection counts and the three missing-README records.
- `validation_report.json`, `validation_summary.md` — final validation checks.
- `key_stats_dump.txt` — plain-text dump of the main numbers used in the reports.

## What is not here

The raw README files, per-repository parsed feature rows, per-repository quality component scores, and subagent working files are not redistributed. They are about 630 MB of third-party text and working state. The scripts in `../scripts/` rebuild them from the GitHub API.

When the pipeline runs, working output goes into `manifest/`, `raw_readmes/`, `datasets/`, `analysis/`, and `agent_outputs/`. Those folders are ignored by git.

## Reproducing

You need Python 3.13, an authenticated GitHub CLI (`gh auth login`), and:

```bash
pip install requests pandas numpy matplotlib tqdm markdown-it-py
```

The scripts read a token at runtime with `gh auth token` and never save it. The exact run order is in [`../docs/README_RESEARCH_METHODOLOGY.md`](../docs/README_RESEARCH_METHODOLOGY.md#11-reproducibility).
