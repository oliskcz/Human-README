# README Research Report

**Dataset:** 5,000 top-starred public GitHub repositories (cutoff 11,416 stars), 4,997 collected READMEs, 3,871 qualifying technical repositories, plus the original top-1,000 benchmark. Discovery and collection: 2026-12-19 to 2026-12-20 UTC.

**Companion documents:** [`README_BEST_PRACTICES.md`](README_BEST_PRACTICES.md) · [`../README_TEMPLATE.md`](../README_TEMPLATE.md) · [`README_RESEARCH_METHODOLOGY.md`](README_RESEARCH_METHODOLOGY.md) · [`../templates/README.md`](../templates/README.md)

“Measured” means deterministic parsing/rubric output. “LLM panel” means independent blinded subagent review. Correlations are associations, not causal effects.

---

## 1. Collection statistics

### 1.1 Discovery and candidate pool

The pool was built in two waves with the GitHub REST Search API, sorted by stars descending in non-overlapping star partitions so no query hit GitHub's 1,000-result window.

| Wave | Star range | Unique repositories found | Retained |
|---|---|---:|---:|
| Wave 1 | >20,000 stars (7 partitions) | 2,421 | 2,421 |
| Wave 2 | 11,001–20,000 stars (9 partitions) | 2,839 | 2,579 |
| **Superset** | **>11,000 stars** | **5,260** | **5,000** |

Wave 2 partition counts: 19,000–20,000 (152), 18,000–18,999 (198), 17,000–17,999 (225), 16,000–16,999 (253), 15,000–15,999 (299), 14,000–14,999 (327), 13,000–13,999 (407), 12,000–12,999 (454), 11,001–11,999 (524). All queries returned `incomplete_results=false`. Candidates were deduplicated by GitHub repository ID and ordered by discovery-time `stargazers_count`; ties were broken by full name.

Because the brief caps analysis at 5,000 repositories, the **top 5,000** of the 5,260-repository superset were retained. The cutoff is **11,416 stars** (`toss/es-toolkit`, candidate rank 5,000); the highest-starred discarded repository is `captbaritone/webamp` at 11,411. The highest-starred candidate is `codecrafters-io/build-your-own-x` at 570,053 stars. Ranks 1–2,421 (all >20,000 stars) are unchanged from the first wave; ranks 2,422–5,000 are the new wave (rank 2,422: `dzhng/deep-research`, 19,996 stars).

### 1.2 Collection outcomes

| Metric | Value |
|---|---:|
| Repositories discovered in superset (>11k stars) | 5,260 |
| Candidate pool retained (top 5,000) | 5,000 |
| Repositories with accessible primary README | 4,997 |
| Missing READMEs (HTTP 404) | 3 |
| Final READMEs fetched directly at recorded commit SHA | 4,996 |
| Final READMEs from verified cached bytes (identical to cache) | 1 (`torvalds/linux`) |
| Raw README files matching recorded SHA-256 | 4,997 / 4,997 |
| Qualifying technical repositories | 3,871 |
| Excluded non-qualifying repositories | 1,129 (1,126 with README + 3 missing README) |
| Top-1,000 benchmark cutoff | 30,264 stars (`jordanbaird/Ice`, candidate rank 1,314) |
| Lowest qualifying repository | 11,416 stars (`toss/es-toolkit`, candidate rank 5,000) |
| Total README characters | 119,119,942 |
| Total CJK-adjusted README words | 13,128,650 |

**Missing READMEs (all excluded):**

| Candidate rank | Repository | Stars | Metadata/exclusion reason |
|---:|---|---:|---|
| 2,364 | `krishnadey30/LeetCode-Questions-CompanyWise` | 20,344 | Company-wise LeetCode question bank; `educational_content` |
| 4,237 | `microsoft/language-server-protocol` | 13,117 | Protocol specification docs repo, no software artifact; `docs_only_software_elsewhere` |
| 4,886 | `Tim9Liu9/TimLiu-iOS` | 11,674 | Curated iOS library lists (`Objective-C.md`, `Swift.md`); `awesome_or_curated_list` |

Because all three missing-README candidates are non-qualifying, all 3,871 qualifying repositories have READMEs. The full working collection keeps metadata in a JSONL without inline README text and raw README bytes in separate files; this public repo does not redistribute the raw corpus. Aggregate summaries are in `../data/` and the collection is reproducible with `../scripts/`.

### 1.3 Exclusions

| Exclusion reason | Repositories | % of 1,129 excluded |
|---|---:|---:|
| `educational_content` | 549 | 48.6% |
| `awesome_or_curated_list` | 221 | 19.6% |
| `resource_or_data_collection` | 153 | 13.6% |
| `prompt_or_config_collection` | 86 | 7.6% |
| `docs_only_software_elsewhere` | 56 | 5.0% |
| `other_non_technical` | 41 | 3.6% |
| `spam_or_placeholder` | 11 | 1.0% |
| `mirror_or_fork` | 7 | 0.6% |
| `profile_or_meta` | 5 | 0.4% |

Roughly half of all exclusions are educational/tutorial/book/question-bank collections and a fifth are awesome/curated lists. Coordinator overrides (16, documented in `../data/eligibility_overrides.json`) retained official full-source project mirrors (Blender, PostgreSQL, GitLab CE, WordPress, VLC, OpenWrt) and installable icon libraries (Font Awesome, Lucide, Simple Icons, Heroicons, Feather, Tabler Icons) while excluding font-only packs and asset dumps. Thirty included and 12 excluded decisions remain low confidence; evidence and confidence are stored for every decision.

### 1.4 Eligibility audit coverage

All 5,000 candidates were audited in 12 non-overlapping cohorts using four concurrent subagents (maximum concurrency 4): eight cohorts for ranks 1–2,421 from the first wave, then four larger cohorts (645/645/645/644) for ranks 2,422–5,000 using compact evidence sheets plus selective full-README inspection. Every decision has a category/project type or an exclusion reason and a short evidence string.

---

## 2. Repository category and language distribution

### 2.1 Categories (qualifying, n = 3,871)

| Category | Repos | % | Mean words | Median words | Mean quality |
|---|---:|---:|---:|---:|---:|
| Framework / library | 996 | 25.7% | 1,385 | 696 | 6.54 |
| Application / open-source software | 916 | 23.7% | 1,570 | 918 | 6.45 |
| AI / ML / data | 642 | 16.6% | 2,287 | 1,639 | 7.18 |
| Developer tools / CLI | 547 | 14.1% | 2,090 | 1,061 | 6.80 |
| Security / cryptography | 142 | 3.7% | 1,701 | 878 | 6.83 |
| Infrastructure / DevOps / cloud | 138 | 3.6% | 1,535 | 842 | 6.69 |
| Networking / distributed systems | 121 | 3.1% | 1,609 | 846 | 6.29 |
| Database / storage | 112 | 2.9% | 1,514 | 1,016 | 6.84 |
| Language / compiler | 75 | 1.9% | 1,105 | 648 | 6.05 |
| API / SDK / platform | 41 | 1.1% | 3,302 | 2,036 | 7.32 |
| Game engine / game development | 36 | 0.9% | 1,077 | 767 | 6.40 |
| OS / kernel | 26 | 0.7% | 1,086 | 506 | 5.70 |
| Other technical | 24 | 0.6% | 2,443 | 1,676 | 6.10 |
| Embedded / hardware | 20 | 0.5% | 1,501 | 961 | 5.64 |
| Scientific / engineering | 20 | 0.5% | 1,686 | 956 | 6.97 |
| Robotics / automation | 15 | 0.4% | 1,394 | 1,205 | 6.48 |

Project types (qualifying): application 1,170; library/SDK 1,108; CLI tool 554; framework 451; backend/API service 141; developer-tool/plugin 119; infrastructure/DevOps 90; other 71; database/storage 62; AI/ML 58; OS/kernel 20; embedded/hardware 18; game 9.

![Category distribution](charts/10_category_distribution.png)

![Category quality](charts/06_category_quality.png)

### 2.2 Primary language (qualifying, top 15)

| Primary language | Repos | % |
|---|---:|---:|
| Python | 779 | 20.1% |
| TypeScript | 736 | 19.0% |
| JavaScript | 470 | 12.1% |
| Go | 377 | 9.7% |
| Rust | 269 | 7.0% |
| C++ | 231 | 6.0% |
| Java | 174 | 4.5% |
| C | 138 | 3.6% |
| C# | 87 | 2.2% |
| Shell | 69 | 1.8% |
| Swift | 67 | 1.7% |
| Kotlin | 64 | 1.7% |
| PHP | 61 | 1.6% |
| Ruby | 38 | 1.0% |
| Jupyter Notebook | 35 | 0.9% |

![Language distribution](charts/11_language_distribution.png)

README text is likely English in **89.7%** of qualifying repos; the heuristic identifies Chinese (zh) in 250 (6.5%), other/unclassified 146 (3.8%), Japanese 2, Russian 2. These are heuristic language labels, not authoritative detection.

---

## 3. README length statistics

| Statistic (CJK-adjusted words) | Qualifying (n=3,871) | Top 1,000 | Ranks 1,001+ (n=2,871) | All 4,997 READMEs | Excluded (n=1,126) |
|---|---:|---:|---:|---:|---:|
| Mean | 1,724.5 | 2,045.9 | 1,612.6 | 2,627.3 | 5,730.9 |
| Median | 976 | 1,086.5 | — | 1,044 | 1,565.5 |
| Standard deviation | 2,528.5 | 2,985.6 | — | 12,178.8 | — |
| p25 / p75 | 505.5 / 1,925.5 | — | — | 512 / 2,278 | — |
| p90 / p95 / p99 | 3,848 / 5,629.5 / 11,697.2 | — | — | 5,105.4 / 8,550.2 / 23,151.4 | — |
| Minimum / maximum | 1 / 48,211 | — | — | 1 / 751,632 | — |

Excluded repositories are much longer on average because they include awesome lists, books, and tutorial indexes. Among technical projects, the distribution remains right-skewed: median under 1,000 words, mean 1,725.

**Word-count buckets (qualifying):**

| Bucket | READMEs | % |
|---|---:|---:|
| <100 words | 98 | 2.5% |
| 100–399 words | 603 | 15.6% |
| 400–999 words | 1,272 | 32.9% |
| 1,000–2,499 words | 1,206 | 31.2% |
| 2,500–4,999 words | 445 | 11.5% |
| ≥5,000 words | 247 | 6.4% |

**Intro length:** median **49 words**, mean 79.1. **54.2%** are 20–120 words; **8.0%** have zero intro words; **19.5%** exceed 120 words.  
**Formats (qualifying):** Markdown 3,789 (97.9%), RST-converted 65 (1.7%), AsciiDoc-converted 8 (0.2%), plain text 9 (0.2%).

![README length distribution](charts/02_readme_length_distribution.png)

---

## 4. Structure and section statistics

- **Headings:** mean 17.5, median 13, p90 33, p99 82.
- **Top-level sections:** mean 8.3, median 7, p75 11, p90 14.
- **Maximum heading depth:** depth 2 23.5%, depth 3 **43.3%**, depth 4 24.3%, depth 5 4.6%, depth 6 0.9%, depth 1 2.0%, no headings 1.4%.
- **Title identity:** H1 present in 74.1%; starts with H1 71.4%; effective project title 99.4% after styled HTML headings, title-like first headings, or repo-name fallback.
- **Hierarchy hygiene:** 19.3% have at least one skipped heading level; 11.3% have more than one H1 (some use H1 as a deliberate section level).
- **HTML and centering:** 83.9% contain raw HTML; 46.5% use centered header HTML.
- **TOC:** 19.4% overall; **33.8%** among 1,000+-word READMEs, meaning **66.2% of long READMEs lack a TOC**. READMEs with a TOC average 7.66 vs. 6.43 without (Measured). Collapsible sections are used by 14.7% (mean quality 7.40 vs. 6.54); tables by 38.5% (7.24 vs. 6.31).

### 4.1 Section frequency (any heading; qualifying, top 25)

| Section category | READMEs | % of 3,871 | Top-level % | Median top-level relative position |
|---|---:|---:|---:|---:|
| installation | 2,121 | 54.8% | 41.1% | 0.20 |
| contributing | 1,981 | 51.2% | 45.8% | 0.75 |
| license | 1,945 | 50.3% | 45.6% | 1.00 |
| documentation | 1,447 | 37.4% | 30.8% | 0.50 |
| quickstart | 1,406 | 36.3% | 32.1% | 0.20 |
| features | 1,400 | 36.2% | 30.4% | 0.14 |
| about | 1,264 | 32.7% | 26.6% | 0.00 |
| usage | 1,199 | 31.0% | 22.7% | 0.33 |
| development | 1,161 | 30.0% | 20.6% | 0.56 |
| acknowledgements | 1,080 | 27.9% | 24.3% | 0.89 |
| examples | 968 | 25.0% | 16.0% | 0.33 |
| deployment | 934 | 24.1% | 10.8% | 0.43 |
| community | 933 | 24.1% | 17.5% | 0.70 |
| changelog | 908 | 23.5% | 15.5% | 0.33 |
| configuration | 744 | 19.2% | 10.0% | 0.46 |
| models_data | 676 | 17.5% | 9.4% | 0.38 |
| prerequisites | 658 | 17.0% | 8.6% | 0.29 |
| architecture | 654 | 16.9% | 11.7% | 0.38 |
| sponsors | 615 | 15.9% | 13.1% | 0.67 |
| plugins | 596 | 15.4% | 8.6% | 0.50 |
| troubleshooting | 591 | 15.3% | 10.6% | 0.63 |
| cli | 573 | 14.8% | 6.3% | 0.44 |
| support | 508 | 13.1% | 11.6% | 0.80 |
| api | 461 | 11.9% | 6.7% | 0.44 |
| testing | 448 | 11.6% | 5.9% | 0.66 |
| security | 403 | 10.4% | 7.9% | 0.71 |

![Section frequency](charts/03_section_frequency.png)

![Section ordering](charts/04_section_ordering.png)

### 4.2 Typical ordering

Among top-level sections (0 = first, 1 = last; Measured):

1. **About/overview** — 0.00 (n=1,016); 82.7% in first three sections.
2. **Features** — 0.14 (n=1,161); 76.5% in first three.
3. **Quick start / getting started** — 0.20 (n=1,218); 68.8% in first three.
4. **Installation** — 0.20 (n=1,559); 70.3% in first three.
5. **Usage / examples** — 0.33 (n=808 / 576); ~50% / 45.8% in first three.
6. **Architecture, deployment, CLI, API, configuration, performance** — 0.38–0.47.
7. **Documentation** — 0.50 (n=1,118); 32.4% in last three.
8. **Development / testing** — 0.56–0.64.
9. **Contributing / community / security** — 0.70–0.75; 65.4% of contributing sections are in the last three.
10. **Acknowledgements** — 0.89 (n=625); 86.9% in last three.
11. **License** — 1.00 (n=1,760); 93.8% in last three.

**First content section:** about 13.5%, installation 11.0%, features 9.7%, quick-start 7.5%, other/unmatched 28.1%, TOC 4.1%, documentation 3.3%, changelog 3.1%.  
**Final top-level section:** license 31.5%, contributing 8.8%, acknowledgements 6.3%, other 23.3%.

---

## 5. Element and onboarding statistics

| Element | Count | % of 3,871 |
|---|---:|---:|
| Badges (any) | 2,957 | 76.4% |
| Header badge wall (≥8 badges in header) | 441 | 11.4% |
| Logo/banner or header image | 2,933 | 75.8% |
| Screenshot/preview-like image | 1,679 | 43.4% |
| GIF | 555 | 14.3% |
| Video link | 536 | 13.8% |
| Architecture/diagram signal | 890 | 23.0% |
| Tables | 1,491 | 38.5% |
| Collapsible `<details>` | 570 | 14.7% |
| Table of contents | 751 | 19.4% |
| External docs link or documentation section | 3,288 | 84.9% |
| License info | 2,626 | 67.8% |
| Contributing info | 2,434 | 62.9% |
| Changelog/release info | 2,052 | 53.0% |
| Security info | 728 | 18.8% |
| Citation info | 335 | 8.7% |
| Code of conduct | 326 | 8.4% |
| Demo or visual | 2,292 | 59.2% |
| Emoji (any) | 1,701 | 43.9% |
| Centered header HTML | 1,799 | 46.5% |

![Element prevalence](charts/07_element_prevalence.png)

### 5.1 Code and installation

- **Any code blocks:** 2,920 READMEs (75.4%); **≥3 code blocks:** 2,210 (57.1%); untagged blocks in 1,235 (31.9%). Mean 8.3 blocks, median 3, p90 21, p99 72.
- **Top code-block languages:** bash 1,488 docs, sh 519, python 383, shell 292, js 266, json 222, text 219, html 200, powershell 184, javascript 154, bibtex 153, yaml 140.
- **Installation section:** 2,121 (54.8%); **install command detected anywhere:** 2,573 (66.5%); **package-manager install:** 2,361 (61.0%); Docker 499 (12.9%); source build 765 (19.8%); prerequisites info 2,032 (52.5%).
- Among READMEs with an installation heading: **81.1% (1,719/2,121)** contain a command somewhere; **60.7% (1,288/2,121)** put a code block inside the installation/prerequisites section.
- Among READMEs with both installation and usage sections: installation precedes usage **57.2% (767/1,340)**.
- **Installation methods (docs %):** npm 27.3%, git clone 23.6%, source build 19.8%, pip/Python 18.8%, Docker 12.9%, Homebrew 10.6%, install script 8.0%, Linux package managers 7.9%, Go 4.6%, Windows package managers 4.4%, Cargo 3.4%, Maven/Gradle 1.6%, IaC/Kubernetes 1.2%, .NET 0.9%, Composer 0.8%, RubyGems 0.7%.
- **Onboarding:** quickstart 36.3%, getting-started 34.7%, usage 31.0%, minimal example 32.9%. Among READMEs with quickstart or usage heading, **53.6% (1,212/2,261)** include a code block in those sections.

### 5.2 Badges, images, and links

- Badge count: mean 5.3, median 4, p90 10, p95 15, p99 44.3, max 422. Buckets: 0 = 914 (23.6%), 1–5 = 1,742 (45.0%), 6–15 = 1,025 (26.5%), 16+ = 190 (4.9%).
- Content images: mean 4.8, median 2, p90 10, p99 56.9, max 380; **27.0% have none**.
- Mean image alt-text coverage among 3,213 image-bearing READMEs: **0.805** (median 1.0).
- External links: mean 36.1, median 23, p90 69, p99 293.9. Docs-target links: mean 7.0, median 3, p90 16.

---

## 6. Quality score distribution

Automated quality scores (1–10; 3,871 qualifying READMEs): **mean 6.67, median 6.90, SD 1.39, range 1.40–9.47**.

| Overall bucket | Count | % |
|---|---:|---:|
| 1–2 | 80 | 2.07% |
| 3–4 | 348 | 8.99% |
| 5–6 | 1,615 | 41.72% |
| 7–8 | 1,796 | 46.40% |
| 9–10 | 32 | 0.83% |

**Dimension scores (qualifying, n=3,871):**

| Dimension | Mean | Median | SD | Min | Max | Weight |
|---|---:|---:|---:|---:|---:|---:|
| Clarity | 7.98 | 8.52 | 1.86 | 1.32 | 10.0 | 0.14 |
| Structure | 6.69 | 6.74 | 1.56 | 1.31 | 10.0 | 0.11 |
| First impression | 7.76 | 7.95 | 1.71 | 1.77 | 10.0 | 0.09 |
| Onboarding | 6.43 | 6.16 | 2.39 | 1.12 | 10.0 | 0.13 |
| Installation | 6.80 | 7.02 | 2.36 | 1.06 | 10.0 | 0.10 |
| Examples | 6.37 | 6.74 | 2.79 | 1.00 | 10.0 | 0.10 |
| Documentation | 6.19 | 6.44 | 2.14 | 1.12 | 10.0 | 0.09 |
| Visual presentation | 5.60 | 6.06 | 2.03 | 1.77 | 10.0 | 0.06 |
| Technical depth | 4.95 | 4.80 | 1.99 | 1.42 | 10.0 | 0.07 |
| Maintainability | 6.06 | 6.17 | 1.53 | 1.62 | 10.0 | 0.06 |
| Professionalism | 7.17 | 7.17 | 1.51 | 2.63 | 10.0 | 0.05 |

![Quality distribution](charts/05_quality_distribution.png)

**Scope comparisons:**

| Scope | n | Mean quality | Median | SD |
|---|---:|---:|---:|---:|
| All candidate READMEs | 4,997 | 6.31 | 6.55 | 1.56 |
| Qualifying | 3,871 | 6.67 | 6.90 | 1.39 |
| Top-1,000 benchmark | 1,000 | 6.86 | 7.10 | 1.34 |
| Qualifying ranks 1,001+ | 2,871 | 6.60 | 6.82 | 1.40 |
| Excluded non-qualifying (with README) | 1,126 | 5.09 | 5.17 | 1.51 |

The top-1,000 benchmark remains slightly stronger than the rest of the qualifying pool (6.86 vs. 6.60), but stars barely correlate with README quality (Pearson **0.068**, Spearman **0.081** across all 3,871 qualifying repos).

**Stub/pointer READMEs:** 37 qualifying READMEs (0.96%) have fewer than 40 words and ≤1 heading, with scores 1.40–1.62. They include the original 20 (`vercel/next.js`, `colinhacks/zod`, `vuetifyjs/vuetify`, `directus/directus`, `tokio-rs/axum`, `biomejs/biome`, `rome/tools`, etc.) and 17 from the extension (e.g., `ccusage/ccusage`, `unocss/unocss`, `apache/hadoop`, `pre-commit/pre-commit`, `Chainlit/chainlit`, `PaddlePaddle/PaddleDetection`, `marko-js/marko`, `apollographql/apollo-server`, `dagster-io/dagster`, `PlasmoHQ/plasmo`, `dotnet/coreclr`). Within the top 1,000 there are 11 such stubs.

**Highest-scoring READMEs (automated overall):** `huggingface/speech-to-speech` 9.47; `Tracer-Cloud/opensre` 9.41; `libracoder/kiri` 9.40; `realm/SwiftLint` 9.37; `thedotmack/claude-mem` 9.29; `jpillora/chisel` 9.23; `bee-san/Ciphey` 9.22; `expressjs/express` 9.21; `NandhaKishorM/laya` 9.21; `comet-ml/opik` 9.19; `sharkdp/bat` 9.16; `OpenBMB/VoxCPM` 9.14; `NVIDIA/SkillSpector` 9.13; `react-grid-layout/react-grid-layout` 9.13; `coreui/coreui-free-bootstrap-admin-template` 9.13; `pyenv/pyenv` 8.99; `opendataloader-project/opendataloader-pdf` 8.99.

---

## 7. Correlations and comparisons

### 7.1 Correlations with automated quality (qualifying; associations, not causal)

| Variable | Pearson r | Spearman ρ |
|---|---:|---:|
| Stars | 0.068 | 0.081 |
| README words | 0.316 | 0.562 |
| Heading count | 0.389 | 0.596 |
| Top-level section count | 0.392 | 0.558 |
| Code block count | 0.338 | 0.678 |
| Badge count | 0.104 | 0.234 |
| Content image count | 0.069 | 0.280 |
| Table count | 0.226 | 0.356 |
| External link count | 0.174 | 0.391 |
| Docs-target links | 0.163 | 0.353 |
| Intro words | 0.063 | 0.196 |

Stars vs. README words: Pearson **0.073**. The near-zero stars–quality relationship confirms that star count selects the sample but does not measure README quality. Structural size/code metrics correlate moderately, partly because the rubric uses related signals and partly because stubs/promotional pages drive the low end.

![Length vs quality](charts/08_length_vs_quality.png)

### 7.2 Quality by element presence (mean overall score)

| Element | With (n) | Without (n) | Difference |
|---|---:|---:|---:|
| Install command | 7.28 (2,573) | 5.46 (1,298) | +1.82 |
| Package-manager install | 7.34 (2,361) | 5.61 (1,510) | +1.74 |
| External docs link/section | 6.90 (3,288) | 5.33 (583) | +1.57 |
| Minimal example | 7.69 (1,272) | 6.17 (2,599) | +1.52 |
| Table of contents | 7.66 (751) | 6.43 (3,120) | +1.23 |
| Installation section | 7.19 (2,121) | 6.04 (1,750) | +1.15 |
| Quick-start section | 7.37 (1,406) | 6.27 (2,465) | +1.10 |
| Badges (any) | 6.90 (2,957) | 5.91 (914) | +0.99 |
| Demo or visual | 7.07 (2,292) | 6.09 (1,579) | +0.98 |
| Usage section | 7.33 (1,199) | 6.37 (2,672) | +0.96 |
| Tables | 7.24 (1,491) | 6.31 (2,380) | +0.93 |
| Architecture section | 7.43 (654) | 6.51 (3,217) | +0.92 |
| Collapsible sections | 7.40 (570) | 6.54 (3,301) | +0.86 |
| Screenshots | 7.12 (1,679) | 6.32 (2,192) | +0.80 |
| Contributing info | 6.91 (2,434) | 6.26 (1,437) | +0.65 |
| License info | 6.88 (2,626) | 6.23 (1,245) | +0.65 |
| GIF | 7.21 (555) | 6.58 (3,316) | +0.63 |
| Security info | 7.06 (728) | 6.58 (3,143) | +0.48 |

**Interpretation warning:** these are not independent causal effects. The automated rubric includes several of these elements, and the LLM calibration only partly confirms them; read differences as “READMEs doing X also tend to score higher by structural and qualitative standards.”

### 7.3 Quality by README length and badge count

| Length bucket | n | Mean quality | Median |
|---|---:|---:|---:|
| <100 words | 98 | 2.71 | 2.55 |
| 100–399 | 603 | 5.47 | 5.50 |
| 400–999 | 1,272 | 6.60 | 6.65 |
| 1,000–2,499 | 1,206 | 7.17 | 7.32 |
| 2,500–4,999 | 445 | 7.46 | 7.61 |
| 5,000+ | 247 | 7.61 | 7.79 |

| Badge bucket | n | Mean quality |
|---|---:|---:|
| 0 | 914 | 5.91 |
| 1–5 | 1,742 | 6.83 |
| 6–15 | 1,025 | 7.00 |
| 16+ | 190 | 6.96 |

Length helps up to roughly 600–1,000 words and flattens afterward. Badge-related quality gains plateau after five badges and decline slightly at 16+, while header walls were penalized by LLM reviewers. The LLM panel also flagged long promotional/news-heavy pages that automated scores over-rewarded (e.g., `9001/copyparty`, `microsoft/qlib`, `OpenBMB/ChatDev`).

### 7.4 Top-1,000 vs. expanded qualifying ranks

| Metric | Top 1,000 | Ranks 1,001+ (n=2,871) |
|---|---:|---:|
| Mean words | 2,045.9 | 1,612.6 |
| Mean headings | 18.8 | 17.1 |
| Mean quality | 6.86 | 6.60 |
| Badges | 80.1% | 75.1% |
| TOC | 23.2% | 18.1% |
| Screenshots | 46.1% | 42.4% |
| GIFs | 14.0% | 14.5% |
| Tables | 44.5% | 36.4% |
| Collapsible | 20.2% | 12.8% |
| Docs link/section | 89.8% | 83.3% |
| License info | 71.9% | 66.4% |
| Contributing info | 71.9% | 59.7% |
| Install command | 70.5% | 65.1% |
| Package-manager install | 65.3% | 59.5% |
| Quick-start section | 43.4% | 33.9% |
| Minimal example | 33.2% | 32.7% |
| Architecture/diagram | 26.3% | 21.8% |
| Security info | 24.0% | 17.0% |

Top-1,000 repositories are somewhat more likely to include navigation, onboarding, contributing, and trust sections—differences mostly in the 5–12 percentage-point range. Minimal examples and GIFs are nearly identical across rank bands.

### 7.5 High-quality vs. low-quality prevalence gaps

Top 20% (n≈774) vs. bottom 20% (n≈774) by automated score (Measured; rubric partly encodes these signals):

| Signal | Top 20% | Bottom 20% | Gap |
|---|---:|---:|---:|
| Package-manager install | 96.4% | 13.7% | +82.7 pp |
| Any install command | 98.8% | 19.0% | +79.9 pp |
| CLI-style code | 94.1% | 17.3% | +76.8 pp |
| Minimal example | 75.7% | 2.1% | +73.6 pp |
| API-style code | 72.1% | 7.8% | +64.3 pp |
| Installation section | 79.8% | 22.1% | +57.8 pp |
| Quick-start section | 65.4% | 9.7% | +55.7 pp |
| Prerequisites info | 73.1% | 25.1% | +48.1 pp |
| Demo or visual | 80.4% | 33.2% | +47.2 pp |
| Tables | 62.5% | 16.3% | +46.2 pp |
| Table of contents | 46.9% | 3.4% | +43.5 pp |
| Usage section | 54.0% | 11.5% | +42.5 pp |
| Deployment section | 46.0% | 6.9% | +39.1 pp |
| Screenshots | 62.8% | 23.9% | +38.9 pp |

Section prevalence gaps follow the same shape: installation +57.8 pp, quickstart +55.7, usage +42.5, deployment +39.1, configuration +37.1, examples +35.0, CLI +30.2, license +29.7, features +29.5, architecture +29.1, about +27.1, contributing +26.5, models/data +25.1, development +23.1, prerequisites +22.1.

Sections with the largest mean-quality difference when present vs. absent: installation +1.15, TOC +1.12, quickstart +1.10, configuration +1.09, CLI +1.03, deployment +1.00, usage +0.96, architecture +0.92, API +0.91, examples +0.89, performance +0.81, models/data +0.78, testing +0.78, plugins +0.73, prerequisites +0.71.

**Common gaps (all qualifying):** stubs 37 (0.96%); no code blocks 951 (24.6%); no install command 1,298 (33.5%); no install section 1,750 (45.2%); no quickstart/usage 1,610 (41.6%); no license info 1,245 (32.2%); no docs link/section 583 (15.1%); header badge wall 441 (11.4%); no content images 1,046 (27.0%); no TOC among 1,000+-word docs 1,257 (66.2%).

---

## 8. Independent LLM calibration

Stratified samples were blind-scored by subagents using the same 11-dimension rubric (no automated scores visible until after writing). The original top-1,000 sample (120), expanded ranks 1,001–1,849 sample (96), and new qualifying ranks 1,850–3,871 sample (48) total **264 independently reviewed READMEs**.

| Sample | n | LLM mean | Auto mean | Bias (LLM−auto) | MAE | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Top-1,000 (ranks 1–1,000) | 120 | 7.01 | 6.83 | +0.18 | 0.76 | 0.701 | 0.525 |
| Expanded (ranks 1,001–1,849) | 96 | 7.15 | 6.64 | +0.52 | 0.89 | 0.721 | 0.618 |
| New qualifying (ranks 1,850–3,871) | 48 | 7.01 | 6.60 | +0.42 | 0.94 | 0.655 | 0.497 |
| **Pooled** | **264** | **7.06** | **6.72** | **+0.35** | **0.84** | **0.693** | **0.545** |

**Top-1,000 sample:** strongest agreement for installation, examples, onboarding, and technical depth; weakest for structure, maintainability, professionalism, clarity, and first impression.  
**Expanded sample:** cohort r ranged 0.615–0.809, MAE 0.77–1.03. Strongest dimensions: examples (r=0.74), installation (0.69), onboarding (0.59), technical depth (0.59); weakest: maintainability (0.26), documentation (0.40), professionalism (0.41), visual (0.43).  
**New qualifying sample (ranks 1,850–3,871):** cohort r ranged 0.595–0.769 and MAE 0.75–1.07. Strongest dimensions: installation (r=0.72), examples (0.67), visual presentation (0.61), technical depth (0.58); weakest: maintainability (0.02), structure (0.36), professionalism (0.40), documentation (0.45).

**Illustrative disagreements:**
- **Under-credited visual/showcase pages:** `flatpickr` (auto 3.52 vs LLM 6.49), `g-helper` (5.11 vs 7.29), `visual-explainer` pages, and other product-showcase READMEs with sparse code.
- **Over-credited promotional/section-rich HTML pages:** `banana-slides` (auto 8.46 vs LLM 7.21), `9001/copyparty` (8.57 vs 7.04), `microsoft/qlib` (8.80 vs 7.17), `OpenBMB/ChatDev` (8.37 vs 7.00), `hugohe3/ppt-master` (7.78 vs 6.08), `tt-a1i/archify` (7.74 vs 6.13).
- **Docs-first READMEs:** concise framework READMEs such as Vite (auto 5.24, LLM 7.21) and Django are under-rated when install/usage live behind docs links, though pointer stubs remain correctly low.
- **Non-standard/hub structures:** hub READMEs for large projects (e.g., `apache/superset`, `denoland/deno`, `Nutlope/hallmark`) can score low structurally without being bad landing pages.

### 8.1 Expanded pool qualitative notes (ranks 1,850–3,871)

- New qualifying cohorts (506/505/505/506 repos) average 6.65, 6.56, 6.49, and 6.61 automated quality. Stubs remain concentrated at the bottom (`PaddleDetection` 1.40, `Chainlit`/`marko`/`apollo-server` 1.41).
- The same onboarding gaps recur: in the 1,850–2,355 cohort, install commands and minimal examples separate scores; tier-4 notes highlight 25.5% of repos without code blocks and 32.1% without install commands.
- New exemplars: `huggingface/speech-to-speech` (9.47), `Tracer-Cloud/opensre` (9.41), `libracoder/kiri` (9.40), `realm/SwiftLint` (9.37), `DVWA` (9.12), `jpillora/chisel` (9.23).
- Visual project pages can be under-scored by structural metrics; promotional HTML pages can be over-scored. Both remain reasons to pair the automated index with human/LLM review.

![LLM calibration](charts/09_llm_calibration.png)

---

## 9. Notable findings

1. **Five thousand candidates, nearly five thousand READMEs, 3,871 technical projects.** Adding 2,579 lower-star candidates brought the qualifying pool to 3,871 and confirmed the earlier patterns on a much broader sample. Only 3 READMEs were unavailable, all from excluded repos.
2. **Stars still do not measure README quality.** Across 3,871 qualifying repos, stars–quality correlation is r=0.068 (Spearman 0.081). The top-1,000 cutoff (30,264) and bottom qualifying ranks (11,416) contain both excellent and weak READMEs.
3. **Installation and onboarding are the highest-signal practical patterns.** READMEs with an install command average 7.28 vs. 5.46 without (+1.82); package-manager install +1.74; minimal example +1.52; docs link +1.57; quick-start section +1.10.
4. **Section presence is not enough.** Only 60.7% of READMEs with an installation heading have a code block in that section; 33.5% have no detectable install command anywhere; 24.6% have no code blocks at all.
5. **Typical technical READMEs are under 1,000 words.** Median 976; 51.0% are under 1,000 words; only 6.4% exceed 5,000. Excluded collections are much longer (mean 5,731 words) and explain the huge all-README mean (2,627).
6. **Long READMEs need navigation more than most have.** Only 19.4% of READMEs have a TOC; 66.2% of 1,000+-word READMEs lack one. TOCs are associated with +1.12–1.23 quality points.
7. **Badges are standard but saturate.** 76.4% use badges (median 4; p99 44.3; max 422); 11.4% have 8+ in the header. Quality rises from 5.91 (0 badges) to 6.83 (1–5) but flattens at 7.00 (6–15) and 6.96 (16+).
8. **Visual proof varies by project type.** Screenshots appear in 61.6% of applications, 51.3% of AI/ML, 28.0% of libraries, and 8.0% of language/compiler READMEs. A CLI or compiler without a screenshot is not deficient.
9. **Category differences persist.** AI/ML (7.18 mean; install command 85.1%, quickstart 72.1%) and API/SDK/platform repos (7.32; 3,302 average words) lead; applications average 6.45 with install commands in 57.1% and minimal examples in only 18.7%; OS/kernel (5.70), embedded/hardware (5.64), and language/compiler (6.05) are more concise docs/build-first categories.
10. **Docs-first is valid; pointer stubs are not.** Short framework READMEs that route to maintained docs can serve readers well; landing pages whose whole README is `packages/x/README.md` remain a clear failure (37 qualifying stubs).
11. **Formatting hygiene is still uneven.** 19.3% skip heading levels; 11.3% have duplicate H1s; 31.9% leave at least one code block untagged; 83.9% contain raw HTML (often centered logos/badges).
12. **Automated and LLM scores agree moderately.** Pooled n=264: r=0.693, ρ=0.545, MAE 0.84, LLM mean 7.06 vs auto 6.72. Agreement is strongest on installation/examples/visual/technical depth and weakest on maintainability, structure, professionalism, and documentation—semantic judgment remains necessary.
13. **Expanded eligibility surfaces near-mirror and borderline categories.** Official full-source mirrors (GCC, Blender, PostgreSQL, GitLab CE, WordPress, VLC, OpenWrt) and installable icon libraries are in; font-only packs, curated icon/theme directories, questionnaire banks, and prompt-only skills are out.
14. **Independent review is most useful where automated scores over/under-shoot.** Visual showcase pages with thin code are under-credited; HTML-heavy promotional pages with many sections are over-credited. Best-practice advice must therefore be qualitative as well as structural.

---

## 10. Representative examples

### Strong READMEs (automated + LLM/cohort inspection)

- [`huggingface/speech-to-speech`](https://github.com/huggingface/speech-to-speech) (9.47) — new top-scoring README; clear pipeline positioning, setup, runnable usage, docs.
- [`Tracer-Cloud/opensre`](https://github.com/Tracer-Cloud/opensre) (9.41), [`libracoder/kiri`](https://github.com/libracoder/kiri) (9.40), [`realm/SwiftLint`](https://github.com/realm/SwiftLint) (9.37) — strong new-wave onboarding/docs.
- [`expressjs/express`](https://github.com/expressjs/express) (9.21) — concise identity, install, immediate API example, docs hub.
- [`sharkdp/bat`](https://github.com/sharkdp/bat) (9.16), [`sharkdp/fd`](https://github.com/sharkdp/fd) (8.93) — CLI install matrix + commands + examples + docs.
- [`OpenBMB/VoxCPM`](https://github.com/OpenBMB/VoxCPM) (9.14), [`ggml-org/whisper.cpp`](https://github.com/ggml-org/whisper.cpp) (8.94) — AI/ML prerequisites, install/build, runnable inference examples.
- [`opendataloader-project/opendataloader-pdf`](https://github.com/opendataloader-project/opendataloader-pdf) (8.99) — pip install, three-line example, capability matrix, benchmark table.
- [`react-grid-layout/react-grid-layout`](https://github.com/react-grid-layout/react-grid-layout) (9.13), [`GoogleChrome/lighthouse`](https://github.com/GoogleChrome/lighthouse) (8.95), [`immutable-js/immutable-js`](https://github.com/immutable-js/immutable-js) (8.89) — clean library/framework onboarding and docs.
- [`vitejs/vite`](https://github.com/vitejs/vite) (auto 5.24, LLM 7.21) and [`django/django`](https://github.com/django/django) — concise docs-first strategies that the structural rubric under-rates.

### Anti-pattern examples

- **Pointer stubs:** `vercel/next.js`, `colinhacks/zod`, `tokio-rs/axum`, `biomejs/biome`, `directus/directus`, `TeamNewPipe/NewPipe`, `refinedev/refine`, `PaddlePaddle/PaddleDetection`, `Chainlit/chainlit`, `marko-js/marko`, `apollographql/apollo-server`.
- **Promotional/news-heavy monoliths (LLM panel):** `9001/copyparty` (28,102 words; LLM 7.04 vs auto 8.57), `microsoft/qlib` (8.80 vs 7.17), `OpenBMB/ChatDev` (8.37 vs 7.00), `hugohe3/ppt-master` (7.78 vs 6.08), `tt-a1i/archify` (7.74 vs 6.13), `banana-slides` (8.46 vs 7.21).
- **Sponsor/badge walls:** `webpack/webpack` (261 badges / 269 raw images, mostly sponsor/backer logos), `openclaw/openclaw` (661 image tags, 648 contributor avatars).
- **Thin landing pages for applications:** `JunkFood02/Seal` (3.69; screenshots/downloads, no build/usage), `alibaba/p3c` (3.55; raw `<font>` headings, no install), `mantinedev/mantine` (4.22; badge row + package bullets, no install/code).
- **Under-credited visual pages (LLM panel):** `flatpickr` (auto 3.52 vs LLM 6.49), `g-helper` (5.11 vs 7.29).

---

## 11. Human-sounding templates and variants

To make README guidance immediately usable, the workspace now includes:

- [`../README_TEMPLATE.md`](../README_TEMPLATE.md) — standard human-voiced template.
- [`../templates/versions/minimal.md`](../templates/versions/minimal.md), [`standard.md`](../templates/versions/standard.md), [`full.md`](../templates/versions/full.md) — three size versions.
- Nine project-type templates under `../templates/project-types/`: library/SDK, framework, CLI, application, backend/API, infrastructure/DevOps, AI/ML, embedded/hardware, OS/kernel.
- [`../templates/HUMAN_VOICE_GUIDE.md`](../templates/HUMAN_VOICE_GUIDE.md) — concrete guidance for avoiding AI/brochure tone, grounded in the reviewer findings on hype, sponsor clutter, and badge/emoji walls.

---

## 12. Research limitations

- **Time-bound star snapshot:** the 5,000-repository pool is the top of a >11,000-star superset at discovery (2026-12-19/20 UTC); live stars change. The 5,000th candidate cutoff is 11,416 stars, and 260 repositories from the >11,000-star superset (11,401–11,411 stars at the boundary) were intentionally discarded to respect the 5,000 cap.
- **Eligibility is expert judgment:** 5,000 decisions require interpretation; borderline icon libraries, agent-skill bundles, mirrors, live-service docs, fonts, and educational code are documented with evidence and confidence. Thirty included and 12 excluded decisions are flagged low confidence. Coordinator overrides are transparent but subjective.
- **Landing README only:** GitHub's `/readme` endpoint returns the preferred root README; monorepo pointer READMEs are analyzed as-is and package-level READMEs are not substituted.
- **Heuristic structural metrics:** heading taxonomy, installation-command regexes, badge/image detection, docs-link detection, and language guesses are approximate. 97.9% of qualifying READMEs are Markdown; RST/AsciiDoc conversions cover common syntax only.
- **Automated quality rubric:** reproducible and evidence-backed, but over-credits some long/promotional or section-rich pages and under-credits visual/docs-first pages. LLM calibration covers 264 stratified READMEs (n=120 top-1,000, 96 expanded, 48 new qualifiers) and is not ground truth. The newer 2,022 qualifying repos are structurally scored and eligibility-audited; only a 48-README stratified sample received blind LLM review.
- **Missing READMEs:** 3 candidates returned HTTP 404; all are excluded non-qualifying repos, so README-level denominators are unaffected for qualifying statistics.
- **No causal or outcome inference:** associations between README elements and stars/quality do not demonstrate that an element causes more stars, adoption, or better software. No download, usage, or contributor-outcome data were measured.
- **Small category samples:** OS/kernel (26), embedded/hardware (20), scientific (20), robotics (15) remain directional; larger groups (frameworks 996, applications 916, AI/ML 642) are more reliable.

---

## 13. Artifacts and reproducibility

| Artifact | Path |
|---|---|
| Main guide | [`README_BEST_PRACTICES.md`](README_BEST_PRACTICES.md) |
| Reusable template | [`../README_TEMPLATE.md`](../README_TEMPLATE.md) |
| Version + project-type templates | [`../templates/README.md`](../templates/README.md) |
| Human voice guide | [`../templates/HUMAN_VOICE_GUIDE.md`](../templates/HUMAN_VOICE_GUIDE.md) |
| This report | [`README_RESEARCH_REPORT.md`](README_RESEARCH_REPORT.md) |
| Methodology | [`README_RESEARCH_METHODOLOGY.md`](README_RESEARCH_METHODOLOGY.md) |
| Aggregate data summaries (JSON/CSV, rubric, validation) | [`../data/`](../data) |
| Raw README bytes + full working corpus | Not redistributed here; reproducible via scripts |
| Charts | [`charts/`](charts/) |
| Pipeline scripts | [`../scripts/`](../scripts) |

End-to-end validation results are in [`../data/validation_report.json`](../data/validation_report.json) and [`../data/validation_summary.md`](../data/validation_summary.md). Reproduction steps are in [`README_RESEARCH_METHODOLOGY.md`](README_RESEARCH_METHODOLOGY.md).
