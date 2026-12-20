# README Research Methodology

**Project:** Large-Scale Research of Top-Starred GitHub Repositories — Engineering the Optimal README Standard  
**Workspace:** `C:\Users\olisk\Documents\github_research`  
**Data snapshot:** 2026-12-19 to 2026-12-20 (UTC)  
**Final scale:** 5,000 candidates (top slice of a 5,260-repository >11,000-star superset), 4,997 READMEs collected, 3,871 qualifying technical repositories, 264 independent blind LLM reviews.

This document explains the discovery, eligibility audit, README collection, parsing, statistical analysis, quality evaluation, LLM validation, subagent orchestration, validation, limitations, and reproduction steps.

---

## 1. Research scope

The original target was the 1,000 most-starred qualifying repositories. At the user's request, the analysis was expanded to as many candidates as practical with a hard cap of **5,000 repositories**. The final dataset contains:

| Scope | Definition | Repositories |
|---|---|---:|
| Discovered superset | All public non-fork repositories with >11,000 stars at discovery | 5,260 |
| Candidate pool | Top 5,000 of the superset by discovery-time stars | 5,000 |
| README-analyzed pool | Candidates with a retrievable primary README | 4,997 |
| Qualifying technical pool | Candidates passing the eligibility audit | 3,871 |
| Top-1,000 benchmark | First 1,000 qualifying repositories by stars | 1,000 |

The 5,000th candidate is `toss/es-toolkit` at 11,416 stars; the 260 lowest-starred repositories from the >11,000-star superset were not retained to respect the cap. The original top-1,000 benchmark cutoff is unchanged: 30,264 stars (`jordanbaird/Ice`, candidate rank 1,314), next `JaidedAI/EasyOCR` at 30,236. The first 1,849 qualifying ranks (all >20,000 stars) are also unchanged from the first wave; new qualifying repos begin at global rank 1,850 (`dzhng/deep-research`, 19,996 stars).

---

## 2. Repository discovery and ranking

### 2.1 GitHub API constraints checked before implementation

GitHub REST Search documentation was checked before implementing discovery. Key constraints:
- Search returns at most **1,000 results per query**, regardless of pagination.
- Per-page maximum is 100; search has a tighter rate limit (30 requests/minute authenticated) than core REST.
- Results are sorted at query time; live star counts drift.

Discovery therefore used **non-overlapping star-range partitions**, each with fewer than 1,000 results, and paced requests at ~2.3–2.4 seconds per page. Authenticated requests used a token read at runtime from `gh auth token`; the token was never printed, saved, or written to datasets.

### 2.2 Two discovery waves

**Wave 1 (ranks 1–2,421; >20,000 stars)** — `scripts/discover_repositories.py`, seven partitions:
`stars:>=100000` (149), `stars:50000..99999` (405), `stars:40000..49999` (257), `stars:35000..39999` (206), `stars:30000..34999` (320), `stars:25000..29999` (450), `stars:20000..24999` (634). Sum: 2,421; all `incomplete_results=false`.

**Wave 2 (superset 5,260; 11,001–20,000 stars)** — `scripts/extend_candidates_to_5000.py`, nine partitions:
`stars:19000..20000` (152), `stars:18000..18999` (198), `stars:17000..17999` (225), `stars:16000..16999` (253), `stars:15000..15999` (299), `stars:14000..14999` (327), `stars:13000..13999` (407), `stars:12000..12999` (454), `stars:11001..11999` (524). Sum: 2,839 new unique items; 2,421 + 2,839 = 5,260. All `incomplete_results=false`.

### 2.3 Candidate ranking and cap

All candidates were deduplicated by GitHub repository ID, ordered by discovery-time `stargazers_count` descending, and tie-broken by `full_name`. Wave 1 stars are from the 2026-12-19 snapshot; wave 2 stars are from the 2026-12-20 extension run. Because every wave-1 repository has >20,000 stars and every wave-2 result has ≤20,000 stars, no cross-wave ordering ambiguity arises. The top 5,000 were retained; the 260 lowest wave-2 candidates (cutoff below 11,416 stars; highest discarded: `captbaritone/webamp`, 11,411) were logged in `manifest/search_queries_5000.json` and excluded from the capped pool.

Permanent `candidate_rank` 1..5,000 was assigned. `manifest/candidates.json` and `manifest/candidates_5000.json` hold the final pool; `manifest/candidates_2421.json` preserves the first-wave list.

---

## 3. Eligibility criteria and audits

### 3.1 Inclusion rule

INCLUDE when the primary artifact is original, functional software or software-engineering infrastructure:
- languages, compilers, interpreters, runtimes;
- libraries, SDKs, APIs, frameworks, plugin systems, package managers, build tools, CLIs, editors;
- operating systems, kernels, drivers, firmware, embedded/hardware engineering projects;
- databases, storage engines, search/data infrastructure;
- networking, distributed systems, cloud/infrastructure/DevOps tools;
- AI/ML/data-science toolkits, frameworks, model implementations intended for use;
- cybersecurity/cryptography tools and security-testing software;
- applications, platforms, self-hosted services, apps, open-source games;
- game engines, graphics/rendering engines, robotics/automation, scientific/engineering software;
- installable agent-skill/plugin libraries or harnesses when they ship substantive executable/scripted tooling.

### 3.2 Exclusion rule

EXCLUDE when the primary artifact is:
- `awesome_or_curated_list`: awesome lists, curated link/resource directories;
- `educational_content`: roadmaps, tutorials, courses, books, interview/study guides, teaching code collections;
- `profile_or_meta`: profile READMEs/templates, community/protest/meta pages;
- `resource_or_data_collection`: non-software data, templates, wordlists, lists, font-only packs, prompt/asset collections without substantive standalone tooling;
- `docs_only_software_elsewhere`: documentation/spec/style/learning sites whose software lives elsewhere;
- `prompt_or_config_collection`: prompt/rule/config collections with no meaningful executable project;
- `mirror_or_fork`: redundant mirrors/redundant forks that do not represent independent projects;
- `spam_or_placeholder`: spam, placeholder, or no meaningful project;
- `other_non_technical`: anything else without a meaningful technical/software project.

Popularity, README length, and language never determine eligibility.

### 3.3 Audit execution

Eligibility was audited in **12 non-overlapping cohorts** with at most **four concurrent subagents**:
- Cohorts 1–4: ranks 1–1,600 (400 each) — initial top-1,000 filter.
- Cohorts 5–8: ranks 1,601–2,421 (205/205/205/206) — completed the first-wave audit.
- Cohorts 9–12 (`eligibility_5000_cohort_001..004`): ranks 2,422–3,066, 3,067–3,711, 3,712–4,356, 4,357–5,000 (645/645/645/644).

For the 2,579 new candidates, compact evidence sheets included name, stars, language, description, topics/flags, README size/code counts, top headings, lead excerpt, and a **rough `auto_hint`** (`likely_include_software`, `uncertain`, `likely_exclude_*`, `missing_readme_metadata_only`). Subagents were explicitly instructed that hints are not evidence: they audited every row against the description/headings/lead and opened full READMEs for uncertain, mismatched, missing-README, or borderline cases. The hints were only a triage aid.

Every decision record contains `rank`, `full_name`, `decision`, `category`, `project_type`, `exclusion_reason`, `confidence`, and `evidence` (≤220 chars). Coordinator validation enforced rank continuity, full-name match, and enum validity. Ambiguous calls were allowed to remain `low`/`medium` confidence rather than forced to high certainty.

### 3.4 Coordinator overrides

Sixteen documented coordinator overrides are recorded in `datasets/eligibility_overrides_all.json` (published copy: `../data/eligibility_overrides.json`):
- **Included:** `FortAwesome/Font-Awesome`, `virattt/ai-hedge-fund`, `elementalsouls/Claude-BugHunter`, `openwrt/openwrt`; `blender/blender`, `postgres/postgres`, `gitlabhq/gitlabhq`, `WordPress/WordPress`, `videolan/vlc` (official full-source mirrors of independent projects); `lucide-icons/lucide`, `simple-icons/simple-icons`, `tailwindlabs/heroicons`, `feathericons/feather`, `tabler/tabler-icons` (installable npm/framework icon libraries with build/tooling, treated consistently with Font Awesome).
- **Excluded:** `sickn33/agentic-awesome-skills` (primary artifact is a curated awesome-style skills catalog) and `NARKOZ/hacker-scripts` (novelty joke scripts).

Overrides are included in `manifest/eligibility_decisions_all.json`. Final confidence counts include 30 low-confidence includes and 12 low-confidence excludes; all are preserved for audit.

### 3.5 Final qualifying results

Of 5,000 candidates: **3,871 qualifying** (77.4%) and **1,129 excluded** (22.6%):
`educational_content` 549, `awesome_or_curated_list` 221, `resource_or_data_collection` 153, `prompt_or_config_collection` 86, `docs_only_software_elsewhere` 56, `other_non_technical` 41, `spam_or_placeholder` 11, `mirror_or_fork` 7, `profile_or_meta` 5.

Qualifying categories: framework/library 996; application software 916; AI/ML 642; developer tools/CLI 547; security/crypto 142; infra/DevOps/cloud 138; networking/distributed 121; database/storage 112; language/compiler 75; API/SDK/platform 41; game engine/gamedev 36; OS/kernel 26; other technical 24; embedded/hardware 20; scientific/engineering 20; robotics/automation 15. Project types: application 1,170; library/SDK 1,108; CLI 554; framework 451; backend/API 141; dev tool/plugin 119; infra/DevOps 90; other 71; database/storage 62; AI/ML 58; OS/kernel 20; embedded/hardware 18; game 9.

---

## 4. README identification, collection, and preservation

### 4.1 Identification

GitHub's official `GET /repos/{owner}/{repo}/readme` endpoint was called for every candidate (2,579 new calls in wave 2; the first 2,421 were cached in wave 1). It returns GitHub's preferred primary repository README at the default branch, covering `README.md`, `README.MD`, `readme.md`, `README.rst`, `README.markdown`, `README.adoc`/`.asciidoc`, and extensionless `README`. Returned filename, path, blob SHA, HTML URL, download URL, and bytes were recorded.

This deliberately treats the root/preferred README as the **landing README**; package-level READMEs inside monorepos are not substituted. Pointer READMEs such as `packages/next/README.md` are therefore analyzed as-is and flagged as stubs when <40 words and ≤1 heading.

### 4.2 Final collection at commit SHAs

Wave 2 final collection (`scripts/collect_final_5000.py`):
- **HEAD commit SHA/date/message:** fetched via batched GraphQL (`repository.defaultBranchRef.target` Commit) in chunks of 50 repositories; 2,579 records, 0 missing SHAs.
- **Languages:** REST `GET /repos/{owner}/{repo}/languages` for each new candidate, with rate-limit retry; byte breakdown stored sorted descending.
- **README at exact SHA:** `https://raw.githubusercontent.com/{owner}/{repo}/{sha}/{path}` saved under `raw_readmes/all_candidates/rank_XXXX/<README>`; if a raw fetch failed, cached candidate bytes were used and recorded.

Aggregate totals: **4,997 accessible READMEs**, of which **4,996** were fetched from raw at the recorded commit SHA and **1** (`torvalds/linux`) used byte-identical cached content after a transient raw failure (`readme_cache_match=true`). All 4,997 saved files exist and match their recorded SHA-256.

### 4.3 Missing READMEs

Three candidates returned HTTP 404 for `/readme`:
- rank 2,364 `krishnadey30/LeetCode-Questions-CompanyWise` (20,344 stars) — excluded `educational_content`;
- rank 4,237 `microsoft/language-server-protocol` (13,117 stars) — excluded `docs_only_software_elsewhere`;
- rank 4,886 `Tim9Liu9/TimLiu-iOS` (11,674 stars) — excluded `awesome_or_curated_list`.

They are documented in `datasets/collection_errors_all.json`; all are non-qualifying, so all 3,871 qualifying repositories have READMEs.

### 4.4 Source separation and safety

- Original raw README bytes are preserved untouched in `raw_readmes/rank_XXXX/` (top-1,000 global rank), `raw_readmes/candidates/rank_XXXX/` (candidate README cache), and `raw_readmes/all_candidates/rank_XXXX/` (final wave-2 + overall collection).
- `datasets/collected_readmes_all.jsonl` intentionally stores **metadata without inline `readme_text`** (4,997- and 5,000-row metadata files total ~15 MB). During collection, an aggregate JSONL containing every README's raw text triggered a Windows Defender detection (`SCRIPT0045`) because one security-focused README contains a PowerShell download/execute example. The metadata-only JSONL avoids packaging untrusted script text into an aggregate artifact; parsers read each raw README file individually. No code was executed. This is recorded here as both a reproducibility and safety note.
- Raw README bytes, parsed features, quality scores, and LLM interpretations remain separate files; processing never overwrites source bytes.

---

## 5. Parsing and feature extraction

`scripts/parse_markdown.py` (feature extractor) and `scripts/parse_all_candidates.py` (batch runner) process all 4,997 available READMEs; `datasets/readme_features_all.jsonl` has 5,000 feature records (three marked `readme_available=false`).

- **Markdown:** `markdown-it-py` 4.2.0, CommonMark with tables + strikethrough enabled and HTML on. Tokens provide headings, fenced/indented code, inline code, tables, HTML blocks/inline, links, images, paragraphs.
- **HTML:** raw `<h1>`–`<h6>` and `<img>` elements are extracted, including alt text inside HTML headings (for logo-based titles such as Flutter) and image width/height (tiny icons ≤40 px excluded from content images).
- **RST and AsciiDoc:** converted in memory to synthetic Markdown (heading underlines/overlines, code blocks/directives, link targets/substitutions, image macros, AsciiDoc image/link macros) while raw bytes stay unchanged. Qualifying formats: Markdown 3,789; RST 65; AsciiDoc 8; plain text 9. Across all 4,997: 4,905/71/10/11.
- **Word counts:** `word_count_raw` uses `len(text.split())`; `word_count` adds `round(CJK-like chars / 1.5)` as an approximate word equivalent for Chinese/Japanese/Korean text. English values are unchanged. Intro words use the same adjustment.
- **Headings/title/intro:** title comes from the first H1 near the top, else a non-generic title-like first heading, else the repo name (recorded as `title_source`); `has_project_title` captures visible identity for styled HTML. Top-level section level adapts to consistent H1-section style or title/TOC-H2 + H3-content style. Intro spans the text after the title/tagline/first heading to the next heading. `intro_list_items` captures lead feature bullets.
- **Section taxonomy:** normalized headings matched against 33 categories: `toc`, `license`, `citation`, `security`, `prerequisites`, `contributing`, `development`, `testing`, `installation`, `quickstart`, `usage`, `examples`, `screenshots`, `features`, `about`, `documentation`, `architecture`, `configuration`, `api`, `cli`, `deployment`, `performance`, `models_data`, `plugins`, `roadmap`, `changelog`, `faq`, `troubleshooting`, `community`, `support`, `sponsors`, `acknowledgements`, `star_history`. Priority order selects a primary category when multiple patterns match; ambiguous headings stay `other`.
- **Installation methods:** regex detection for 16 method families (npm, pip/Python, brew, Linux package managers, Windows package managers, Cargo, Go, RubyGems/Bundler, Composer, .NET, Maven/Gradle, Docker, IaC/Kubernetes, git clone, source build, install scripts), plus section-level code-block counts.
- **Visuals:** badges recognized by domain/pattern; content images exclude badges, HTML icons ≤40 px, and avatar/sponsor/contributor-wall domains; logos/banners separated from product images; screenshot-like images use keyword + plausible-content-image heuristic; GIFs, architecture images, tables, collapsible `<details>`, alt-text coverage recorded.
- **Links:** markdown/HTML links, anchor text tracking, docs target detection (known docs domains/paths like `/docs`, `/guide`, `/learn`, `/reference` and anchor words), community/sponsor/demo/video/download/registry links.
- **Tone/language:** emoji count, hype-word matches (`revolutionary`, `blazingly fast`, `world-class`, `next-generation`, etc.), exclamation count, TODO/placeholder markers, non-ASCII/CJK ratios, plain-text lead language guess.

The parser is deterministic but heuristic; section presence is not proof of content quality, which is why structural analysis is paired with LLM review.

---

## 6. Statistical analysis

`scripts/analyze_expanded.py` computes five scopes: all available READMEs (4,997), qualifying (3,871), top-1,000 (1,000), qualifying ranks 1,001+ (2,871), and excluded with README (1,126). It outputs:
- `../data/structural_analysis.json` (qualifying + comparisons; primary structural output);
- `analysis/structural_analysis_all_candidates.json`, `_top1000.json`, `_excluded.json`;
- `../data/quality_scores_all_summary.json` (qualifying summary + per-repo scores/evidence), `quality_scores_all_candidates.json`, `quality_scores_top1000.json`;
- `../data/category_analysis.json` (+ `_top1000.json`);
- `../data/scope_comparison.json`, `../data/section_frequencies.csv`.

Methods: explicit denominators for every percentage; mean/median/SD/quantiles; word/intro/depth buckets; section prevalence (any-heading and top-level), median relative ordering, first/last section frequencies, transitions, sequences; element prevalence; installation-method frequencies; Pearson and Spearman correlations; length/badge bucket quality; feature-present vs absent mean quality; high-vs-low quality (top/bottom 20%) prevalence gaps; section presence quality differences; category/project-type/prevalence/quality tables; primary and additional language aggregates; common-gap counts. All denominators and bucket sums are checked in validation.

---

## 7. Quality evaluation methodology

### 7.1 Rubric and anchors

READMEs are scored 1–10 on 11 dimensions: **Clarity, Structure, First impression, Onboarding, Installation, Examples, Documentation, Visual presentation, Technical depth, Maintainability, Professionalism**. Anchors: 1 = absent/harmful; 5 = adequate/usable with clear gaps; 10 = exemplary, complete, accurate, concise, discoverable, well-integrated. Full definitions, anchors, component weights, and overall weights are stored in `../data/quality_rubric.json` and reproduced in `README_BEST_PRACTICES.md`.

### 7.2 Deterministic implementation

`scripts/evaluate_quality.py` computes component scores (0–1) from parsed signals, weights them (sum 1.0 per dimension), and applies a dimension-specific convex calibration:

`score = 1 + 9 × (weighted_component_coverage ^ gamma_d)`

with `gamma`: clarity 2.16, structure 1.94, first_impression 2.24, onboarding 1.57, installation 1.69, examples 1.53, documentation 1.43, visual_presentation 1.68, technical_depth 1.26, maintainability 2.56, professionalism 3.30. Exponents were fixed before LLM comparison, based on component coverage distributions (not star counts). Overall score weights: clarity 0.14, structure 0.11, first_impression 0.09, onboarding 0.13, installation 0.10, examples 0.10, documentation 0.09, visual_presentation 0.06, technical_depth 0.07, maintainability 0.06, professionalism 0.05.

Context-aware adjustments:
- **Stub/pointer READMEs** (<40 words, ≤1 heading): dimension caps (clarity/structure 2.0; onboarding/installation/examples 1.5; documentation 3.0; visual/tech 2.0; maintainability/professionalism 3.0).
- **Docs-first credit:** concise READMEs (<1,800 adjusted words) that explicitly route to external docs and lack inline examples receive partial credit floors for onboarding, installation, and examples—never full credit.
- **Source-first/project-type credit:** OS/kernel/embedded/language projects get build/source context credit; applications/games get download/demo credit; backend/infra get container/deployment credit; libraries/frameworks/CLIs/AI get package-manager credit.
- Each row in `datasets/quality_scores_all.jsonl` stores dimension scores, every component score/weight/contribution, positive signals, gaps, context notes, stub flag, and docs-first flag.

All 4,997 available READMEs were scored (`scripts/evaluate_quality_all.py`), including excluded ones for scope comparisons. Qualifying mean: 6.67; top-1,000: 6.86; ranks 1,001+: 6.60; excluded: 5.09.

### 7.3 Independent LLM blind evaluation

Four persistent subagent sessions (max concurrency 4) were used. Sample packets omitted automated scores; each subagent wrote a validated blind score file before running a comparison script; blind scores were never retroactively edited to match automated results.

| Sample | Block design | n | LLM mean | Auto mean | Bias | MAE | Pearson r | Spearman ρ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Top-1,000 | 4 cohorts × 30 (6 per quality quartile + 6 extra) | 120 | 7.01 | 6.83 | +0.18 | 0.76 | 0.701 | 0.525 |
| Ranks 1,001–1,849 | 4 cohorts × 24 (6 per quartile) | 96 | 7.15 | 6.64 | +0.52 | 0.89 | 0.721 | 0.618 |
| Ranks 1,850–3,871 | 4 cohorts × 12 (3 per quartile) | 48 | 7.01 | 6.60 | +0.42 | 0.94 | 0.655 | 0.497 |
| **Pooled** | — | **264** | **7.06** | **6.72** | **+0.35** | **0.84** | **0.693** | **0.545** |

Calibration files: `agent_outputs/cohort_00X/quality_calibration_00X.json`, `agent_outputs/expanded_cohort_00X/quality_calibration_00X.json`, `agent_outputs/newqual_cohort_00X/quality_calibration_00X.json`.

Dimension agreement was strongest for installation, examples, visual presentation, and technical depth; weakest for maintainability, structure, professionalism, documentation, and clarity. Automated scores were **not re-fit** to LLM ratings to avoid overfitting. Observed failure modes: automated rubric over-credits promotional/section-rich pages and under-credits visual showcase or docs-first pages; these are reported as limitations.

### 7.4 Qualitative cohort review

- **Top-1,000:** four subagent cohorts (ranks 1–250, 251–500, 501–750, 751–1000) produced structured `cohort_analysis.json` (metrics, calibration summary, strongest/weakest examples, category observations, findings, mistakes). A refresh pass corrected parser/score changes; a coordinator-requested normalization pass fixed one cohort's schema; an earlier false claim about pointer-stub content was traced to candidate-rank/global-rank path confusion and retracted.
- **Expanded qualifying (ranks 1,001–1,849):** four cohorts (212/212/213/212) with 24 blind samples each and full cohort analyses.
- **New qualifying (ranks 1,850–3,871):** four cohorts (506/505/505/506) with 12 blind samples each and short notes; all 48 samples passed validation.

Coordinator validation rejected unsupported claims, checked cited examples/ranks/scores against the final datasets, and recomputed all headline numbers from JSON directly.

---

## 8. Subagent task distribution and concurrency

Maximum concurrency was strictly **4** throughout; the same four subagent sessions were reused across phases.

| Phase | Concurrency | Assignment | Outputs |
|---|---:|---|---|
| Top-1,600 eligibility | 4 | Ranks 1–400, 401–800, 801–1200, 1201–1600 | `eligibility_decisions_cohort_001..004.json` |
| Remaining 821 eligibility | 4 (2+2 slots as freed) | Ranks 1601–1805, 1806–2010, 2011–2215, 2216–2421 | `eligibility_decisions_cohort_005..008.json` |
| Top-1,000 cohort analysis + refresh | 4 | Ranks 1–250, 251–500, 501–750, 751–1000 | `cohort_00X/` scores, calibration, analysis, notes |
| New-wave eligibility | 4 | Ranks 2422–3066, 3067–3711, 3712–4356, 4357–5000 | `eligibility_decisions_5000_cohort_001..004.json` |
| Expanded qualifying analysis | 4 | Ranks 1001–1212, 1213–1424, 1425–1637, 1638–1849 | `expanded_cohort_00X/` |
| New qualifying blind review | 4 | Ranks 1850–2355, 2356–2860, 2861–3365, 3366–3871 | `newqual_cohort_00X/` |

No two agents analyzed the same repository within a pass. Coordinator-owned scripts generated input packets, validation, comparisons, aggregation, charts, and all final documents.

---

## 9. Validation and QA

`scripts/validate_all_outputs.py` performs end-to-end checks and writes `../data/validation_report.json`; `scripts/write_validation_summary.py` writes `../data/validation_summary.md`.

Checks include:
- candidate count = 5,000, unique names, contiguous ranks 1..5,000, descending discovery-time stars;
- 4,997 collected READMEs, exactly 3 documented missing (ranks 2364, 4237, 4886); all raw files exist and SHA-256 matches; all collected READMEs have commit SHAs; aggregate JSONL contains no `readme_text`;
- top-1,000 manifest still 1,000 unique, contiguous, stars descending; eligibility decisions cover all 5,000 with valid enums; qualifying manifest matches include decisions and star order; top-1,000 names unchanged; prior 1,849 qualifying order preserved;
- 5,000 feature records (4,997 available); 4,997 unique quality records; every dimension within 1–10; analysis denominators match qualifying count; bucket sums/percentages consistent;
- all top-1,000, expanded, and new-qualifying calibration files `validation=PASS`; cohort examples lie within assigned rank ranges and match current automated scores;
- all four new eligibility cohort files complete (645/645/645/644);
- all four main deliverables exist and are non-trivial; no unresolved placeholders; ≥10 charts exist; templates (versions, 9 project types, human-voice guide) exist.

The final run is reported in `../data/validation_summary.md`; do not rely on any single manual number when the JSON is available.

---

## 10. Limitations

1. **Snapshot & cap.** Star ordering reflects discovery on 2026-12-19/20 UTC. The pool is the top 5,000 of a >11,000-star superset (cutoff 11,416); 260 lower-star repos were dropped to honor the 5,000 cap. Live star drift can change near-ties.
2. **Eligibility judgment.** Categories such as agent skill bundles, icon/asset libraries, official source mirrors, educational code, and prompt collections are inherently judgment calls. Evidence and confidence are stored; 30 included and 12 excluded calls are low confidence; 16 coordinator overrides are documented.
3. **Landing README scope.** Root/preferred README only; package-level READMEs in monorepos are not substituted. Pointer READMEs are analyzed as what GitHub shows.
4. **Heuristic parsing.** Section mapping, install regexes, badge/image classification, docs-link detection, and language guesses have error rates. RST/AsciiDoc conversion is partial; unusual HTML may be misparsed.
5. **Rubric limits.** The automated quality rubric is deterministic and evidence-backed but not a human reading. It can over-credit promotional structure/length and under-credit visual/data-first pages or docs-first pages. Structural quality associations partly reflect rubric construction and are not independent causal estimates.
6. **LLM scope and reliability.** 264 READMEs received blind LLM review (120 top-1,000, 96 ranks 1,001–1,849, 48 ranks 1,850–3,871); remaining qualifying READMEs were scored structurally/automatically. LLM scores are subjective and can be generous or inconsistent; they are calibration/insight, not ground truth.
7. **No causal/outcome claims.** Stars are not quality/adoption metrics; no downloads, retention, contributor, or issue-resolution data were analyzed.
8. **Small categories.** OS/kernel (26), embedded/hardware (20), scientific (20), robotics (15), game (36), API/SDK (41) are directional.
9. **Data safety.** Aggregate text JSONL was avoided after a Defender signature hit on a security README; raw README files remain individually preserved and must not be executed.

---

## 11. Reproducibility

### Environment
- Python 3.13; packages: `requests`, `pandas`, `numpy`, `matplotlib`, `tqdm`, `markdown-it-py` 4.2.0.
- Authenticated GitHub CLI (`gh auth status`). Scripts call `gh auth token` at runtime; token is never persisted.
- Network access to `api.github.com` and `raw.githubusercontent.com`.

### Run order
```text
python scripts/discover_repositories.py               # wave 1: >20k stars (2,421 candidates) + README cache
# eligibility audits cohorts 1-4 (subagents) -> eligibility_decisions_cohort_001..004.json
python scripts/finalize_manifest.py                   # top-1000 benchmark manifest
python scripts/collect_readmes.py                     # exact-commit READMEs for top 1000
python scripts/build_eligibility_inputs_remaining.py  # ranks 1601-2421 audit inputs
# eligibility audits cohorts 5-8 -> eligibility_decisions_cohort_005..008.json
python scripts/finalize_all_manifests.py              # 2,421 qualifying manifest (intermediate)
python scripts/collect_all_candidates.py              # exact-commit READMEs for remaining wave-1 candidates
python scripts/extend_candidates_to_5000.py           # wave 2: 11k-20k partitions -> top 5,000 candidates
python scripts/collect_readme_cache_5000.py           # /readme cache for ranks 2422-5000
python scripts/build_eligibility_inputs_5000.py       # audit inputs for ranks 2422-5000
python scripts/collect_final_5000.py                  # GraphQL commits + languages + raw README@SHA for wave 2
# eligibility audits new cohorts -> eligibility_decisions_5000_cohort_001..004.json
python scripts/rebuild_collected_metadata_5000.py     # metadata-only aggregate JSONL (no inline README text)
python scripts/finalize_5000_manifests.py             # 5,000 decisions, 3,871 qualifying, all-candidate views
python scripts/parse_all_candidates.py                # features for 5,000 records (4,997 READMEs)
python scripts/evaluate_quality_all.py                # 11-dimension scores for 4,997 READMEs
python scripts/build_llm_eval_inputs.py               # top-1000 blind sample packets (if rerunning)
python scripts/refresh_sample_automated_scores.py     # refresh comparison keys after rubric changes
python scripts/build_expanded_cohorts.py              # ranks 1001-1849 sample packets (if rerunning)
python scripts/build_newqual_sample.py                # ranks 1850-3871 sample packets
# subagent blind reviews + cohort analyses; validate with compare_*.py scripts
python scripts/analyze_expanded.py                    # all structural/quality/category stats + calibration pool
python scripts/generate_charts.py                     # charts in docs/charts/
python scripts/validate_all_outputs.py                # end-to-end checks
python scripts/write_validation_summary.py            # readable validation summary
```

Subagent prompts/rubrics are persisted in `agent_outputs/COHORT_ANALYSIS_RUBRIC.md`, `agent_outputs/EXPANDED_COHORT_RUBRIC.md`, and `agent_outputs/audit/AUDIT_RUBRIC.md`; sample packets and outputs allow reruns.

**Public repo vs working pipeline:** the working directories (`manifest/`, `raw_readmes/`, `datasets/`, `analysis/`, `agent_outputs/`) are created locally when running the scripts and are ignored by git. This public repo publishes curated aggregate copies under `../data/` and charts under `charts/`; it does not redistribute the 260 MB raw README corpus or the full per-repository working files.

### File map

| Path | Contents |
|---|---|
| `../data/` | Published aggregate summaries: structural/category/scope stats, rubric, quality summary, eligibility decisions CSV, validation outputs, key stats dump |
| `charts/` | 11 PNG charts referenced by reports |
| `../templates/` | `README.md` chooser, `versions/{minimal,standard,full}.md`, 9 `project-types/*.md`, `HUMAN_VOICE_GUIDE.md` |
| `../scripts/` | Reproducible pipeline, analysis, chart, and validation scripts |
| `manifest/` (working) | Candidates, top-1000 benchmark, qualifying ranking, eligibility decisions/overrides, collection metadata — generated locally, not committed |
| `raw_readmes/` (working) | Original README bytes (`rank_XXXX`, `candidates/rank_XXXX`, `all_candidates/rank_XXXX`) — generated locally, not committed |
| `datasets/` (working) | Metadata-only collected README JSONL, features, per-repo quality scores, logs/errors — generated locally, not committed |
| `analysis/` (working) | Full analysis outputs and key stats — generated locally, not committed |
| `agent_outputs/` (working) | Eligibility inputs/decisions, blind scores, calibration, cohort analyses, notes — generated locally, not committed |

---

## 12. Security and ethics

- No token, credential, or private data was written anywhere; the GitHub CLI token exists only in process memory.
- Only public repository metadata and public README content were collected.
- Rate limits and API terms were respected.
- Security-scanner-triggering content is documented; no README code was executed. Raw files are data only.

*Methodology version: 2.0 — 5,000-candidate expanded analysis with human-voice and project-type templates.*
