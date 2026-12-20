# Validation Summary

**Checks passed:** 101 / 101
**Issues:** 0

| Status | Check |
|---|---|
| PASS | candidate pool has 5000 rows (actual 5000) |
| PASS | 5000 unique candidate full_names |
| PASS | candidate ranks contiguous 1..5000 |
| PASS | candidates sorted descending by discovery-time stars |
| PASS | collected_readmes_all has 5000 metadata rows |
| PASS | 4,997 READMEs collected (actual 4997) |
| PASS | exactly 3 documented missing READMEs (ranks 2364, 4237, 4886) |
| PASS | all 4,997 raw README files exist and match recorded SHA-256 (bad=[]) |
| PASS | all collected READMEs have a recorded latest commit SHA |
| PASS | aggregate metadata JSONL excludes raw README text (raw bytes preserved separately) |
| PASS | top-1000 manifest has 1,000 unique repos |
| PASS | top-1000 global ranks contiguous |
| PASS | top-1000 sorted descending by stars |
| PASS | eligibility decisions cover ranks 1..5000 |
| PASS | eligibility records use valid enums (bad=[]) |
| PASS | qualifying manifest count matches include decisions (3871) |
| PASS | qualifying list sorted by stars and matches include decisions |
| PASS | expanded qualifying top-1000 matches verified top-1000 manifest exactly |
| PASS | qualifying manifest has no duplicates |
| PASS | all prior 1849 qualifying ranks/order preserved after extension |
| PASS | readme_features_all has 5000 rows |
| PASS | features cover 4,997 available READMEs |
| PASS | all qualifying repos have an available README |
| PASS | quality_scores_all has 4,997 unique scored READMEs |
| PASS | dimension clarity scores within 1-10 for all scored READMEs |
| PASS | dimension structure scores within 1-10 for all scored READMEs |
| PASS | dimension first_impression scores within 1-10 for all scored READMEs |
| PASS | dimension onboarding scores within 1-10 for all scored READMEs |
| PASS | dimension installation scores within 1-10 for all scored READMEs |
| PASS | dimension examples scores within 1-10 for all scored READMEs |
| PASS | dimension documentation scores within 1-10 for all scored READMEs |
| PASS | dimension visual_presentation scores within 1-10 for all scored READMEs |
| PASS | dimension technical_depth scores within 1-10 for all scored READMEs |
| PASS | dimension maintainability scores within 1-10 for all scored READMEs |
| PASS | dimension professionalism scores within 1-10 for all scored READMEs |
| PASS | analysis files use qualifying denominator n=3871 |
| PASS | section percentage calculation consistent |
| PASS | README length buckets sum to ~100% |
| PASS | heading depth distribution sums to ~100% |
| PASS | scope comparison counts consistent |
| PASS | top-1000 scope count is 1,000 |
| PASS | top cohort 1 analysis readable with required schema keys |
| PASS | top cohort 1 rank metadata (n=250) |
| PASS | top cohort 1 examples inside cohort and scores match (bad=[]) |
| PASS | top cohort 1 calibration exists |
| PASS | top cohort 1 blind sample validated (n=30) |
| PASS | top cohort 2 analysis readable with required schema keys |
| PASS | top cohort 2 rank metadata (n=250) |
| PASS | top cohort 2 examples inside cohort and scores match (bad=[]) |
| PASS | top cohort 2 calibration exists |
| PASS | top cohort 2 blind sample validated (n=30) |
| PASS | top cohort 3 analysis readable with required schema keys |
| PASS | top cohort 3 rank metadata (n=250) |
| PASS | top cohort 3 examples inside cohort and scores match (bad=[]) |
| PASS | top cohort 3 calibration exists |
| PASS | top cohort 3 blind sample validated (n=30) |
| PASS | top cohort 4 analysis readable with required schema keys |
| PASS | top cohort 4 rank metadata (n=250) |
| PASS | top cohort 4 examples inside cohort and scores match (bad=[]) |
| PASS | top cohort 4 calibration exists |
| PASS | top cohort 4 blind sample validated (n=30) |
| PASS | expanded cohort 1 analysis exists |
| PASS | expanded cohort 1 notes exist |
| PASS | expanded cohort 1 calibration exists |
| PASS | expanded cohort 1 schema and scope label |
| PASS | expanded cohort 1 examples inside cohort and match automated scores (bad=[]) |
| PASS | expanded cohort 1 blind sample validated (n=24) |
| PASS | expanded cohort 2 analysis exists |
| PASS | expanded cohort 2 notes exist |
| PASS | expanded cohort 2 calibration exists |
| PASS | expanded cohort 2 schema and scope label |
| PASS | expanded cohort 2 examples inside cohort and match automated scores (bad=[]) |
| PASS | expanded cohort 2 blind sample validated (n=24) |
| PASS | expanded cohort 3 analysis exists |
| PASS | expanded cohort 3 notes exist |
| PASS | expanded cohort 3 calibration exists |
| PASS | expanded cohort 3 schema and scope label |
| PASS | expanded cohort 3 examples inside cohort and match automated scores (bad=[]) |
| PASS | expanded cohort 3 blind sample validated (n=24) |
| PASS | expanded cohort 4 analysis exists |
| PASS | expanded cohort 4 notes exist |
| PASS | expanded cohort 4 calibration exists |
| PASS | expanded cohort 4 schema and scope label |
| PASS | expanded cohort 4 examples inside cohort and match automated scores (bad=[]) |
| PASS | expanded cohort 4 blind sample validated (n=24) |
| PASS | new eligibility audit cohort 1 output exists and is complete |
| PASS | new eligibility audit cohort 2 output exists and is complete |
| PASS | new eligibility audit cohort 3 output exists and is complete |
| PASS | new eligibility audit cohort 4 output exists and is complete |
| PASS | deliverable exists and non-trivial: README_BEST_PRACTICES.md |
| PASS | deliverable exists and non-trivial: README_TEMPLATE.md |
| PASS | deliverable exists and non-trivial: README_RESEARCH_REPORT.md |
| PASS | deliverable exists and non-trivial: README_RESEARCH_METHODOLOGY.md |
| PASS | report charts exist (11 PNG files) |
| PASS | no unresolved placeholders in README_BEST_PRACTICES.md |
| PASS | no TODO/TBD placeholders in README_BEST_PRACTICES.md |
| PASS | no unresolved placeholders in README_RESEARCH_REPORT.md |
| PASS | no TODO/TBD placeholders in README_RESEARCH_REPORT.md |
| PASS | no unresolved placeholders in README_RESEARCH_METHODOLOGY.md |
| PASS | no TODO/TBD placeholders in README_RESEARCH_METHODOLOGY.md |
| PASS | human-voice and project-type templates exist (14 md files) |
