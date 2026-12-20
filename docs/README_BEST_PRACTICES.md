# README Best Practices: An Evidence-Based Standard for Technical Open-Source Projects

**Research basis:** 5,000 top-starred public GitHub repositories (cutoff 11,416 stars, discovery 2026-12-19/20 UTC), 4,997 collected READMEs, and 3,871 qualifying technical repositories ranked by stars. The original top-1,000 benchmark is preserved as a labeled subset (cutoff 30,264 stars).  
**Companion files:** [`../README_TEMPLATE.md`](../README_TEMPLATE.md) · [`../templates/README.md`](../templates/README.md) (minimal/standard/full versions + 9 project-type templates) · [`../templates/HUMAN_VOICE_GUIDE.md`](../templates/HUMAN_VOICE_GUIDE.md) · [`README_RESEARCH_REPORT.md`](README_RESEARCH_REPORT.md) · [`README_RESEARCH_METHODOLOGY.md`](README_RESEARCH_METHODOLOGY.md)

**How to read the evidence labels:**
- **Measured** — computed directly from the collected READMEs and metadata by the deterministic parser/statistics pipeline.
- **LLM panel** — independent rubric-based blinded review by subagents; useful calibration and interpretation, not ground truth.
- **Expert recommendation** — the authors' judgment informed by the data; not proven causal.

> **Important:** Star count selects the sample; it does not measure README quality. Across 3,871 qualifying READMEs, stars correlate only weakly with automated README quality (Pearson r = 0.068, Spearman ρ = 0.081; Measured). Nothing here shows that a README pattern causes more stars.

---

## 1. Executive summary

1. **Technical READMEs are short documents with a long tail.** The median qualifying README is **976 words** (mean 1,725; p90 3,848; p99 11,697; Measured). The largest group is **400–999 words (32.9%)**, followed by **1,000–2,499 words (31.2%)**; only **6.4%** exceed 5,000. Length is a moderate correlate of rubric quality (Spearman ρ = 0.562) but not a goal; long promotional monoliths and pointer stubs are both failure modes.
2. **Popularity is not quality.** Stars vs. automated quality: **r = 0.068** (Measured). Across the qualifying pool there are **37 pointer/stub READMEs** (11 in the top-1,000 benchmark) whose entire content is a path or notice—e.g., `vercel/next.js`, `vercel/ai`, `tokio-rs/axum`, `colinhacks/zod`, `vuetifyjs/vuetify`, `directus/directus`, `PaddlePaddle/PaddleDetection`, `Chainlit/chainlit`, `marko-js/marko`, `apollographql/apollo-server`—including some of the most-starred repositories.
3. **Concrete commands and runnable snippets carry the strongest onboarding signal.** READMEs with an install command average **7.28/10 vs. 5.46 without (+1.82)**; package-manager install **7.34 vs. 5.61 (+1.74)**; a minimal example **7.69 vs. 6.17 (+1.52)**; a docs link/section **6.90 vs. 5.33 (+1.57)** (Measured; the rubric itself rewards these signals, so treat this as internal-consistency and practical pattern evidence rather than an independent causal estimate).
4. **Core sections are common, not universal:**
   - installation: **54.8%** of qualifying READMEs;
   - contributing: **51.2%**;
   - license: **50.3%**;
   - documentation: **37.4%**;
   - quick start/getting started: **36.3%**;
   - features: **36.2%**;
   - about/overview: **32.7%**;
   - usage: **31.0%**;
   - examples: **25.0%** (Measured).
   About/overview and features typically come first; installation and quick start follow; license is usually last (93.8% of license sections sit in the last three top-level sections; median relative position 1.0; Measured).
5. **Lead with a concise explanation.** Median intro: **49 words**; **54.2%** of READMEs use a 20–120-word intro, **8.0%** have none, and **19.5%** exceed 120 words (Measured). A 20–120-word lead that says what the project is, who it is for, and why it matters is the clearest recurring pattern in strong READMEs.
6. **Badges are standard but should be restrained.** **76.4%** have at least one badge (median 4; p90 10; p99 44.3; max 422). **11.4%** open with a header badge wall (8+ badges); badge buckets are 0 = 23.6%, 1–5 = 45.0%, 6–15 = 26.5%, 16+ = 4.9% (Measured). Quality rises from 5.91 (0 badges) to 6.83 (1–5), then flattens (7.00 for 6–15; 6.96 for 16+), and the LLM panel repeatedly penalized sponsor/badge walls. **Use 2–6 decision-relevant badges.**
7. **Long documents need navigation—and usually don't have it.** Only **19.4%** of qualifying READMEs have a TOC, and **66.2% of 1,000+-word READMEs lack one** (Measured). READMEs with a TOC average **7.66 vs. 6.43** (Measured); collapsible `<details>` (14.7%) average 7.40 vs. 6.54. Add a short TOC once the README passes roughly 1,000 words or 6–8 sections, and reserve `<details>` for optional depth.
8. **Visuals help when they show the product, not when they decorate.** **43.4%** have screenshot/preview images, **14.3%** GIFs, and **23.0%** an architecture/diagram signal; **27.0%** have no content images (Measured). Visual proof matters most for applications (61.6% screenshots), AI/ML (51.3%), and UI frameworks/tools; it is often unnecessary for CLI tools, compilers, and libraries.
9. **Docs-first is valid for frameworks and libraries—if the reader is routed clearly.** A short README that explains the project, shows an install command or direct docs link, gives one example or explicit quick-start link, and links canonical documentation can be excellent. Pointer stubs are not docs-first. In the LLM panel, concise docs-first pages such as Vite (auto 5.24, LLM 7.21) and Django scored better than the structural rubric alone suggested.
10. **Categories differ meaningfully.**
    - Largest groups: **framework/library 996**, **application 916**, **AI/ML 642**, **developer tools/CLI 547** (Measured).
    - Highest automated means (n ≥ 30): **API/SDK/platform 7.32**, **AI/ML 7.18**, **database/storage 6.84**, **security/crypto 6.83**, **developer tools/CLI 6.80**.
    - Lower means: **language/compiler 6.05**, **applications 6.45**, **framework/library 6.54**; small groups **OS/kernel 5.70** (n=26) and **embedded/hardware 5.64** (n=20) are concise, build-first READMEs (Measured).
    - Applications need screenshots, download paths, and first-run guidance; libraries need install commands and minimal examples; compilers/OS/kernels need build/run paths and strong docs links.
11. **Independent LLM validation supports the core signals while exposing structural scoring's limits.** Pooled across **264 stratified, blindly reviewed READMEs** (120 top-1,000; 96 ranks 1,001–1,849; 48 ranks 1,850–3,871): LLM mean **7.06 vs. automated 6.72**, bias **+0.35**, MAE **0.84**, Pearson **r = 0.693**, Spearman **ρ = 0.545** (LLM panel). Agreement is strongest on installation, examples, visual presentation, and technical depth; weakest on maintainability, structure, professionalism, and documentation. Prose quality, accuracy, and context remain partly outside structural measurement.
12. **Sounding human matters.** The best READMEs read like a maintainer explaining the project to a teammate: specific nouns, real commands, uneven but purposeful sections, honest limits, no brochure language. The templates in this workspace are written in that voice; see [`../templates/HUMAN_VOICE_GUIDE.md`](../templates/HUMAN_VOICE_GUIDE.md).

**Bottom line:** the best README is not the longest one. It gives immediate identity and value, a reproduceable path to first success, focused examples, clear documentation exits, and just enough technical/trust detail for its project type. **Write as much as the project needs, and no more.**

---

## 2. Research methodology (summary)

Full details, partition counts, audit rubrics, parser logic, quality anchors, subagent assignments, and reproduction commands are in [`README_RESEARCH_METHODOLOGY.md`](README_RESEARCH_METHODOLOGY.md).

- **Discovery (Measured):** GitHub REST Search API in non-overlapping star partitions (each <1,000 results, `incomplete_results=false`). Wave 1 covered 7 partitions above 20,000 stars (2,421 repos). Wave 2 added 9 partitions from 11,001–20,000 stars (2,839 repos), yielding a 5,260-repo superset; the top **5,000** by stars were retained to honor the 5,000 cap. Cutoff: **11,416 stars** (`toss/es-toolkit`); top candidate: `codecrafters-io/build-your-own-x` at 570,053.
- **Ranking:** candidates sorted by discovery-time stars descending, tie-broken by full name. Eligibility exclusions applied before final ranking. Top-1,000 benchmark cutoff: **30,264 stars** (`jordanbaird/Ice`); next is `JaidedAI/EasyOCR` at 30,236. Lowest qualifying repo: `toss/es-toolkit` at 11,416.
- **Eligibility (audited):** all 5,000 candidates were audited in 12 non-overlapping cohorts by four subagents (max concurrency 4). Qualifying: **3,871**; excluded: **1,129** (educational_content 549; awesome_or_curated_list 221; resource_or_data_collection 153; prompt_or_config_collection 86; docs_only_software_elsewhere 56; other_non_technical 41; spam_or_placeholder 11; mirror_or_fork 7; profile_or_meta 5). Overrides and low-confidence decisions are preserved in [`../data/eligibility_overrides.json`](../data/eligibility_overrides.json) and [`../data/eligibility_decisions_all.csv`](../data/eligibility_decisions_all.csv).
- **Collection (Measured):** **4,997** READMEs retrieved at recorded latest commit SHAs and stored as original bytes with SHA-256. **3** candidates had no README (HTTP 404): `krishnadey30/LeetCode-Questions-CompanyWise`, `microsoft/language-server-protocol`, `Tim9Liu9/TimLiu-iOS`; all three were excluded as non-qualifying, so all 3,871 qualifying repos have READMEs. Qualifying formats: Markdown 3,789, RST 65, AsciiDoc 8, plain text 9.
- **Analysis:** deterministic Markdown/RST/AsciiDoc parsing extracted 80+ structural, content, code, install, link, visual, language, and tone features for all 4,997 READMEs. A transparent 11-dimension, 1–10 rubric scored all 4,997 available READMEs. Four subagents then produced blinded rubric reviews and qualitative cohort analyses for the top-1,000, ranks 1,001–1,849, and a 48-README sample of new qualifying ranks 1,850–3,871.
- **Scope note:** statistics in this document use the **3,871 qualifying READMEs** unless labeled as top-1,000, all-candidate, or excluded. `README_RESEARCH_REPORT.md` reports all scopes.

---

## 3. Dataset overview

| Scope | Repositories | Notes |
|---|---:|---|
| Discovered superset (>11,000 stars, non-forks) | 5,260 | Discovery 2026-12-19/20 UTC |
| Candidate pool retained (top 5,000 by stars) | 5,000 | Cutoff 11,416 stars |
| READMEs collected | 4,997 | 3 missing (HTTP 404), all excluded |
| Qualifying technical repositories | 3,871 | Ranked 1–3,871 by stars |
| Top-1,000 benchmark | 1,000 | Ranks 1–1,000 of qualifying pool |
| Additional qualifying ranks | 2,871 | Ranks 1,001–3,871 |
| Excluded non-qualifying | 1,129 | 1,126 with READMEs, 3 missing README |

**Qualifying category distribution (Measured):**

| Category | Repos | % of qualifying | Mean words (median) | Automated quality mean (1–10) |
|---|---:|---:|---:|---:|
| Framework / library | 996 | 25.7% | 1,385 (696) | 6.54 |
| Application / open-source software | 916 | 23.7% | 1,570 (918) | 6.45 |
| AI / ML / data | 642 | 16.6% | 2,287 (1,639) | 7.18 |
| Developer tools / CLI | 547 | 14.1% | 2,090 (1,061) | 6.80 |
| Security / cryptography | 142 | 3.7% | 1,701 (878) | 6.83 |
| Infrastructure / DevOps / cloud | 138 | 3.6% | 1,535 (842) | 6.69 |
| Networking / distributed systems | 121 | 3.1% | 1,609 (846) | 6.29 |
| Database / storage | 112 | 2.9% | 1,514 (1,016) | 6.84 |
| Language / compiler | 75 | 1.9% | 1,105 (648) | 6.05 |
| API / SDK / platform | 41 | 1.1% | 3,302 (2,036) | 7.32 |
| Game engine / game development | 36 | 0.9% | 1,077 (767) | 6.40 |
| OS / kernel | 26 | 0.7% | 1,086 (506) | 5.70 |
| Other technical | 24 | 0.6% | 2,443 (1,676) | 6.10 |
| Embedded / hardware | 20 | 0.5% | 1,501 (961) | 5.64 |
| Scientific / engineering | 20 | 0.5% | 1,686 (956) | 6.97 |
| Robotics / automation | 15 | 0.4% | 1,394 (1,205) | 6.48 |

**Primary languages (Measured):** Python 779 (20.1%), TypeScript 736 (19.0%), JavaScript 470 (12.1%), Go 377 (9.7%), Rust 269 (7.0%), C++ 231 (6.0%), Java 174 (4.5%), C 138 (3.6%), C# 87 (2.2%), Shell 69 (1.8%), Swift 67 (1.7%), Kotlin 64 (1.7%), PHP 61 (1.6%), Ruby 38 (1.0%), Jupyter Notebook 35 (0.9%). README text is likely English in **89.7%** of qualifying repos; heuristic Chinese 6.5%, other/unclassified 3.8%.

---

## 4. Important statistical findings

All numbers in this section are **Measured** from the 3,871 qualifying READMEs unless noted. Quality associations reflect the automated rubric and are not causal.

### 4.1 Length, structure, and hygiene

- **Words:** median **976**, mean **1,725**, p25 **505.5**, p75 **1,925.5**, p90 **3,848**, p95 **5,629.5**, p99 **11,697**, max **48,211**.
- **Length buckets:** `<100` **2.5%**; `100–399` **15.6%**; `400–999` **32.9%**; `1,000–2,499` **31.2%**; `2,500–4,999` **11.5%**; `≥5,000` **6.4%**.
- **Headings:** mean **17.5**, median **13**; top-level sections mean **8.3**, median **7**. Depth: 2 = 23.5%, 3 = **43.3%**, 4 = 24.3%, 5 = 4.6%, 6 = 0.9%, 1 = 2.0%, none = 1.4%. **19.3%** skip at least one heading level; **11.3%** have multiple H1s.
- **Title identity:** H1 present **74.1%**; starts with H1 **71.4%**; effective project title **99.4%** after styled HTML headings, title-like first headings, or repo-name fallback. Raw HTML appears in 83.9%; centered headers in 46.5%.
- **Intro:** median **49 words**; 54.2% are 20–120 words; 8.0% have none; 19.5% exceed 120.

### 4.2 Section prevalence and ordering

| Section | READMEs | % of 3,871 | Top-level % | Median relative position | Typical role |
|---|---:|---:|---:|---:|---|
| Installation | 2,121 | 54.8% | 41.1% | 0.20 | Early setup |
| Contributing | 1,981 | 51.2% | 45.8% | 0.75 | Late / development |
| License | 1,945 | 50.3% | 45.6% | 1.00 | Final (93.8% in last 3) |
| Documentation | 1,447 | 37.4% | 30.8% | 0.50 | Middle navigation hub |
| Quick start / getting started | 1,406 | 36.3% | 32.1% | 0.20 | Early onboarding |
| Features | 1,400 | 36.2% | 30.4% | 0.14 | Capability framing |
| About / overview | 1,264 | 32.7% | 26.6% | 0.00 | Opening context |
| Usage | 1,199 | 31.0% | 22.7% | 0.33 | After install |
| Development | 1,161 | 30.0% | 20.6% | 0.56 | Contributor setup |
| Acknowledgements | 1,080 | 27.9% | 24.3% | 0.89 | Closing credits |
| Examples | 968 | 25.0% | 16.0% | 0.33 | Practical snippets |
| Deployment | 934 | 24.1% | 10.8% | 0.43 | Ops / server context |
| Community | 933 | 24.1% | 17.5% | 0.70 | Support links |
| Changelog / releases | 908 | 23.5% | 15.5% | 0.33 | Evolution |
| Configuration | 744 | 19.2% | 10.0% | 0.46 | Options |
| Models / data | 676 | 17.5% | 9.4% | 0.38 | AI/ML context |
| Prerequisites | 658 | 17.0% | 8.6% | 0.29 | Setup constraints |
| Architecture | 654 | 16.9% | 11.7% | 0.38 | Technical depth |
| Plugins / integrations | 596 | 15.4% | 8.6% | 0.50 | Ecosystem |
| CLI | 573 | 14.8% | 6.3% | 0.44 | Command reference |
| API | 461 | 11.9% | 6.7% | 0.44 | Interface reference |
| Testing | 448 | 11.6% | 5.9% | 0.66 | Quality / contributors |
| Security | 403 | 10.4% | 7.9% | 0.71 | Trust / reporting |

**First content section:** about 13.5%, installation 11.0%, features 9.7%, quick-start 7.5%, unmatched/project-specific 28.1%, TOC 4.1%, documentation 3.3%.  
**Last top-level section:** license 31.5%, contributing 8.8%, acknowledgements 6.3%, unmatched 23.3%.  
**Ordering evidence:** about median relative position 0.00 (n=1,016; 82.7% in first 3), features 0.14 (n=1,161; 76.5% first 3), installation 0.20 (n=1,559; 70.3% first 3), quickstart 0.20 (n=1,218; 68.8% first 3), usage/examples 0.33, docs 0.50 (n=1,118; 32.4% last 3), contributing 0.75 (n=1,759; 65.4% last 3), acknowledgements 0.89 (n=625; 86.9% last 3), license 1.00 (n=1,760; 93.8% last 3).

The data supports a **default order of information need**, not a rigid template: identity/overview → capabilities → setup/quick start → usage/examples → configuration/architecture/deeper docs → development/community → license/credits. Docs-first libraries can compress setup to a command + link; complex systems may surface architecture or deployment earlier if it determines feasibility.

### 4.3 Onboarding, installation, and code

- **Installation heading:** 54.8%; **any install command:** 66.5%; **package-manager install:** 61.0%; **prerequisites info:** 52.5%. Among READMEs with an installation heading, **81.1%** contain a command somewhere but only **60.7%** have a code block inside the installation/prerequisites section (Measured). An installation section without a command is just an outline.
- **Install methods (docs %):** npm 27.3%, git clone 23.6%, source build 19.8%, pip/Python 18.8%, Docker 12.9%, Homebrew 10.6%, install scripts 8.0%, Linux package managers 7.9%, Go 4.6%, Windows package managers 4.4%, Cargo 3.4%, Maven/Gradle 1.6%, IaC/Kubernetes 1.2%, .NET 0.9%, Composer 0.8%, RubyGems 0.7%.
- **Onboarding:** quickstart/getting started 36.3%, usage 31.0%, minimal example 32.9%. Among READMEs with quickstart or usage heading, **53.6%** include a code block there (Measured).
- **Code presence:** 75.4% have at least one code block; 57.1% have 3+; mean 8.3 blocks, median 3. **31.9%** leave at least one block untagged (Measured). Top code languages: bash 1,488 docs, sh 519, python 383, shell 292, js 266, json 222, text 219, html 200, powershell 184.
- **Install before usage:** among READMEs with both, installation precedes usage 57.2% of the time (Measured).

### 4.4 Visuals, badges, navigation, and links

- **Badges:** 76.4% have any; median 4; p90 10; p99 44.3; max 422. **11.4%** have a header badge wall (8+). Buckets: 0 = 23.6%, 1–5 = 45.0%, 6–15 = 26.5%, 16+ = 4.9%.
- **Content images:** mean 4.8, median 2, p90 10; **27.0% have none**; 43.4% show a screenshot/preview-like image; 14.3% a GIF; 23.0% an architecture/diagram signal; 38.5% use tables; 14.7% use collapsible sections. Mean alt-text coverage among 3,213 image-bearing READMEs: **80.5%**.
- **TOC:** 19.4% overall; **33.8%** of 1,000+-word READMEs; **66.2% of long READMEs lack one**.
- **Links:** median **23** external links (mean 36.1; p90 69; p99 294); median **3** docs-target links; **84.9%** include a docs link or documentation section.

### 4.5 Quality score distribution and associations

Automated overall score (qualifying, 1–10): **mean 6.67, median 6.90, SD 1.39, range 1.40–9.47**; buckets: 1–2 **2.1%**, 3–4 **9.0%**, 5–6 **41.7%**, 7–8 **46.4%**, 9–10 **0.8%**. Top-1,000 mean **6.86**; ranks 1,001+ mean **6.60**; excluded-with-README mean **5.09**; all 4,997 READMEs mean **6.31** (Measured).

**Dimension means (qualifying):**

| Dimension | Mean | Median | Weight |
|---|---:|---:|---:|
| Clarity | 7.98 | 8.52 | 0.14 |
| Structure | 6.69 | 6.74 | 0.11 |
| First impression | 7.76 | 7.95 | 0.09 |
| Onboarding | 6.43 | 6.16 | 0.13 |
| Installation | 6.80 | 7.02 | 0.10 |
| Examples | 6.37 | 6.74 | 0.10 |
| Documentation | 6.19 | 6.44 | 0.09 |
| Visual presentation | 5.60 | 6.06 | 0.06 |
| Technical depth | 4.95 | 4.80 | 0.07 |
| Maintainability | 6.06 | 6.17 | 0.06 |
| Professionalism | 7.17 | 7.17 | 0.05 |

**Correlations with automated quality (qualifying; associations, not causes):**
- Stars: Pearson **0.068**, Spearman **0.081**
- Words: **0.316 / 0.562**
- Headings: **0.389 / 0.596**; top-level sections: **0.392 / 0.558**
- Code blocks: **0.338 / 0.678**
- Tables: **0.226 / 0.356**; docs links: **0.163 / 0.353**; badges: **0.104 / 0.234**; content images: **0.069 / 0.280**
- README words vs. stars: Pearson **0.073**

**Mean quality by README length (Measured):**

| Length bucket | n | Mean quality | Median |
|---|---:|---:|---:|
| <100 words | 98 | 2.71 | 2.55 |
| 100–399 | 603 | 5.47 | 5.50 |
| 400–999 | 1,272 | 6.60 | 6.65 |
| 1,000–2,499 | 1,206 | 7.17 | 7.32 |
| 2,500–4,999 | 445 | 7.46 | 7.61 |
| 5,000+ | 247 | 7.61 | 7.79 |

The `<100` group is dominated by pointer/stub READMEs. Quality rises sharply to ~600–1,000 words and flattens thereafter. **Length is not a target:** the LLM panel penalized 28k-word news/sponsor monoliths (`9001/copyparty` auto 8.57 vs. LLM 7.04; `microsoft/qlib` 8.80 vs. 7.17; `OpenBMB/ChatDev` 8.37 vs. 7.00). The guideline: enough length for first success and necessary depth, then link out.

### 4.6 High-quality vs. low-quality pattern differences

Top 20% (n≈774) vs. bottom 20% (n≈774) by automated score (Measured; convergent evidence, not independent proof):

| Signal | Top 20% | Bottom 20% | Difference |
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

Section-level prevalence gaps: installation +57.8 pp, quickstart +55.7, usage +42.5, deployment +39.1, configuration +37.1, examples +35.0, CLI +30.2, license +29.7, features +29.5, architecture +29.1, about +27.1, contributing +26.5.

Mean quality differences when a section is present vs. absent: installation +1.15, TOC +1.12, quickstart +1.10, configuration +1.09, CLI +1.03, deployment +1.00, usage +0.96, architecture +0.92, API +0.91, examples +0.89, performance +0.81, models/data +0.78, testing +0.78.

**Common gaps (Measured):** stubs 37 (0.96%); no code blocks 951 (24.6%); no install command 1,298 (33.5%); no install section 1,750 (45.2%); no quickstart/usage 1,610 (41.6%); no license info 1,245 (32.2%); no docs link/section 583 (15.1%); header badge wall 441 (11.4%); no content images 1,046 (27.0%); no TOC among 1,000+-word docs 1,257 (66.2%).

### 4.7 LLM calibration and qualitative validation

Pooled across 264 blinded reviews: LLM weighted mean **7.06**, automated **6.72**, bias **+0.35**, MAE **0.84**, Pearson **r = 0.693**, Spearman **ρ = 0.545** (LLM panel).

| Sample | n | LLM mean | Auto mean | Bias | MAE | r | ρ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Top-1,000 | 120 | 7.01 | 6.83 | +0.18 | 0.76 | 0.701 | 0.525 |
| Ranks 1,001–1,849 | 96 | 7.15 | 6.64 | +0.52 | 0.89 | 0.721 | 0.618 |
| Ranks 1,850–3,871 | 48 | 7.01 | 6.60 | +0.42 | 0.94 | 0.655 | 0.497 |
| **Pooled** | **264** | **7.06** | **6.72** | **+0.35** | **0.84** | **0.693** | **0.545** |

Agreement is strongest for installation, examples, visual presentation, and technical depth; weakest for maintainability, structure, professionalism, and documentation. The LLM panel exposed recurring automated-rubric errors:
- **Over-credits promotional/long pages** with many sections, links, and badges (`9001/copyparty`, `microsoft/qlib`, `OpenBMB/ChatDev`, `hugohe3/ppt-master`, `tt-a1i/archify`, `banana-slides`).
- **Under-credits concise docs-first pages** (Vite, Django, Flutter, Ray, LangGraph) where install/usage live behind docs links.
- **Under-credits visual showcase pages** with little code (`flatpickr` auto 3.52 vs. LLM 6.49; `g-helper` 5.11 vs. 7.29).
- **Misjudges hub/landing structures** for large projects (e.g., `apache/superset`, `denoland/deno`).

**Qualitative patterns (LLM panel, corroborated by measured presence):**
- Best READMEs pair immediate setup with concrete snippets and clear navigation.
- Pointer/redirect notices fail as landing pages regardless of package-level docs.
- Long release-news/sponsor openers obscure onboarding even when structural sections exist.
- Visual documentation helps apps/complex systems; logo/sponsor/badge walls do not.
- Honest limits and status notices read as human and credible.

---

## 5. README quality evaluation framework

Full anchors, component weights, and calibration exponents are in [`../data/quality_rubric.json`](../data/quality_rubric.json).

| Dimension | What it evaluates | Score 1 | Score 5 | Score 10 |
|---|---|---|---|---|
| **Clarity** | Speed of understanding what the project is, for whom, and why | No title/usable introduction | Title + short description; context/value thin | Clear title/lead explains problem, audience, value, scope; scannable structure |
| **Structure** | Logical order, hierarchy, section coverage, balance, navigation | Wall of text or pointer stub | Recognizable sections; gaps or unevenness | Clean hierarchy, logical order, complete coverage, balance, TOC when needed |
| **First impression** | Opening identity, tagline, visuals, badge restraint | No recognizable identity; badge wall/clutter | Clear title/opening; conventional presentation | Immediate professional identity; concise lead; purposeful visual; restrained badges; visible value/demo |
| **Onboarding** | Speed to first successful use | No path to run/use | Install or usage exists; first success needs inference | Prerequisites, install, minimal working example, obvious next step; context-appropriate |
| **Installation** | Accuracy/completeness/accessibility of setup for project type | No usable setup guidance | Section + one method; prerequisites/platform gaps | Complete current paths: package manager, prerequisites, platform/source/container as relevant |
| **Examples** | Practical usefulness of code/CLI/API examples | None | One shallow/incomplete example | Concise, runnable, tagged examples for core use, linked to more |
| **Documentation** | Discoverability/navigability of further docs/references/guides | No docs path | Docs link/section; limited depth/navigation | Clear docs + API references + task guides + TOC + obvious route to deeper material |
| **Visual presentation** | Effective, restrained visuals/tables/formatting | None needed or cluttered/broken | Some useful visuals; limited balance/accessibility | Purposeful screenshots/GIF/diagram, alt text, clean tables, restrained badges |
| **Technical depth** | Appropriate architecture/configuration/API/CLI/platform/performance detail | No substance beyond tagline/pointer | Some areas covered; depth/delegation gaps | Substantive focused coverage as relevant + clear delegation to deeper docs |
| **Maintainability** | Ease of keeping accurate, navigable, maintainable | Unmaintainable monolith/stale structure/contentless stub | Reasonably structured/link-rich; some walls/gaps | Modular, navigable, externalizes long content, documents dev/tests/contributing, no placeholders |
| **Professionalism** | Writing quality, consistency, restraint, credibility | Broken formatting/placeholders/hype/no credibility | Clean/readable with occasional hype/clutter/thin trust | Precise restrained prose, consistent Markdown, tasteful visuals/emoji, clear license/contribution/trust |

**Overall weights:** Clarity 0.14, Structure 0.11, First impression 0.09, Onboarding 0.13, Installation 0.10, Examples 0.10, Documentation 0.09, Visual presentation 0.06, Technical depth 0.07, Maintainability 0.06, Professionalism 0.05.

**Use in context:** a short docs-first README can score high on Clarity/Documentation while a long README scores low if unstructured. Do not reward presence of a section when its content is empty or unusable. Judge the repository landing page, not project popularity.

---

## 6. Most valuable README patterns

Ranked by measured association, LLM-panel support, and practical value. **Association is not causation.**

1. **A concise, specific lead (20–120 words) plus a clear title.** 54.2% of qualifying READMEs hit 20–120 words (median 49). Strong leads state what the project is, who it is for, and the main outcome—not a slogan.
2. **A complete quick-start path.** Installation heading (54.8%) + install command (66.5% anywhere) + minimal runnable example (32.9%) remains the strongest onboarding pattern. Quality means: install command 7.28 vs. 5.46; minimal example 7.69 vs. 6.17.
3. **A package-manager primary path with alternatives separated.** 61.0% show a package-manager command; npm 27.3%, pip 18.8%, Docker 12.9%, Homebrew 10.6%. Keep Docker/source/platform options secondary and clearly labeled.
4. **A clear docs exit for frameworks and libraries.** 84.9% include a docs link or documentation section; docs presence associates with +1.57 points. For frameworks with a complete docs site (Vite, Django, Flutter), a concise README plus explicit getting-started/API/examples links is legitimate—as long as the README still explains the project and gives the next step.
5. **Language-tagged examples.** 75.4% include code; 31.9% leave at least one block untagged. Tag blocks (`bash`, `python`, `json`, etc.) and show imports/expected output; code-block count has a strong rank association with quality (Spearman ρ = 0.678).
6. **Purposeful visual proof.** 43.4% have screenshot/preview images, 14.3% GIFs, 23.0% an architecture/diagram signal. Applications show the highest screenshot prevalence (61.6%); AI/ML 51.3%; frameworks/libraries 27.9%; language/compiler 8.0%. One strong image of the core workflow beats a gallery.
7. **Restrained badges (2–6).** Median 4; 11.4% have a header wall of 8+. Quality rises from 5.91 (0 badges) to 6.83 (1–5) and plateaus (7.00 for 6–15; 6.96 for 16+); the LLM panel penalized sponsor/badge walls.
8. **Navigation for long pages.** Only 19.4% have a TOC, yet 66.2% of 1,000+-word READMEs lack one. TOC presence associates with +1.12–1.23 quality points; collapsible `<details>` (14.7%) is useful for optional depth, not core steps.
9. **Sections in information-need order.** About/features (median relative position 0.00–0.14), installation/quickstart (0.20), usage/examples (0.33), architecture/configuration/docs (~0.38–0.50), development/contributing (0.56–0.75), license (1.00). This matches 82.7% of about sections in the first three sections and 93.8% of license sections in the last three.
10. **Proportionate trust and developer signals.** License info 67.8%, contributing info 62.9%, changelog 53.0%, security 18.8%, citation 8.7%, code of conduct 8.4% (Measured). Security and citation matter most for security-sensitive, infrastructure, and research software; they are not universal requirements.

---

## 7. Recommended README structure

The default structure for a serious technical project. Delete optional sections unless they add decision-relevant information. [`../README_TEMPLATE.md`](../README_TEMPLATE.md) implements the standard version; other versions and project types are in [`../templates/`](../templates/README.md).

| Order | Section | Status | Goal |
|---:|---|---|---|
| 1 | Title + one-line value proposition + 2–6 badges (optional logo/banner) | **Required** | Immediate identity and trust |
| 2 | Short overview / why | **Required** | Explain problem, audience, value in 20–120 words |
| 3 | Features / highlights | Recommended (optional for tiny utilities) | 3–6 outcome-focused capabilities |
| 4 | Quick Start (prerequisites, install, minimal example) | **Required** for libraries/SDKs/CLIs/apps/services | First success in minutes |
| 5 | Screenshot / GIF / short demo link | Recommended for visual/apps/AI/ML | Show what it looks like or produces |
| 6 | Installation (package manager, alternatives, platform notes) | Required when non-trivial; optional if Quick Start command suffices | Complete, current setup paths |
| 7 | Usage / examples | **Required** unless Quick Start + docs fully cover it | Practical core workflows |
| 8 | Configuration | Optional / project-dependent | Non-obvious options; link to reference |
| 9 | Architecture / how it works | Optional; recommended for complex systems | Mental model + one diagram |
| 10 | Documentation links | **Required** | Canonical route to deeper material |
| 11 | Development / contributing | Recommended for libraries/frameworks/tools | Contributor setup + links |
| 12 | Project status / roadmap / changelog | Optional | Maturity and maintenance expectations |
| 13 | Security | Recommended when there is a vulnerability surface | Private reporting route |
| 14 | License | **Required** (or clear license link) | Legal clarity |
| 15 | Citation / acknowledgements / sponsors | Optional | Credit and attribution |

**Why this order:** it follows the reader's decision sequence—*What is it? → Can it do what I need? → How do I try it? → How do I use it deeply? → How do I contribute/trust it?*—and matches the observed ordering in the sample. Most READMEs should keep only 5–8 sections.

### 7.1 Size versions and project-type templates

| Axis | Options | When to use |
|---|---|---|
| Size | [`minimal`](../templates/versions/minimal.md) (~100–250 words), [`standard`](../templates/versions/standard.md) (~500–1,200), [`full`](../templates/versions/full.md) (~1,200–2,500+) | Small/docs-first tool; most libraries/frameworks/apps; platforms/services/complex systems |
| Project type | [library/SDK](../templates/project-types/library-sdk.md), [framework](../templates/project-types/framework.md), [CLI](../templates/project-types/cli.md), [application](../templates/project-types/application.md), [backend/API](../templates/project-types/backend-api.md), [infra/DevOps](../templates/project-types/infra-devtools.md), [AI/ML](../templates/project-types/ai-ml.md), [embedded/hardware](../templates/project-types/embedded-hardware.md), [OS/kernel](../templates/project-types/os-kernel.md) | Start from the closest project type, then trim |

---

## 8. Detailed guidance for each section

### 8.1 Title and opening identity
- **Purpose:** identify the project and its core promise in the first screen.
- **Why:** H1 present 74.1%, effective project title 99.4%; visitors must recognize the project instantly. 46.5% use centered HTML headers, usually for a logo/badges; plain `# Project Name` is easier to maintain.
- **Include:** real project name; a one-sentence value proposition; 2–6 decision-relevant badges (release, CI, license, runtime/platform, registry); optional compact logo/banner.
- **Exclude:** badge walls (8+; 11.4%), competing logos, giant banners pushing the explanation below the fold, slogan-only openings.
- **Length/detail:** H1 + 1-line tagline + ≤2–3 badge rows.
- **Status:** Required. **Best fit:** all projects.

### 8.2 Overview / why this project
- **Purpose:** explain the problem, audience, approach, and scope boundary.
- **Why:** 54.2% use a 20–120-word intro (median 49); 8.0% have no intro, often stubs. Clarity is the highest-scoring dimension (mean 7.98).
- **Include:** 1–2 short paragraphs or a lead + 3–5 bullets: what it is, who it is for, why it is different, what is out of scope.
- **Exclude:** company history, full feature inventory, marketing superlatives, long motivation essays.
- **Length/detail:** 20–120 words; up to ~200 if complex, then break or link.
- **Status:** Required. **Best fit:** all.

### 8.3 Features / highlights
- **Purpose:** let readers judge capability fit quickly.
- **Why:** Features appear in 36.2% of READMEs and typically sit first (median relative position 0.14; 76.5% in first three).
- **Include:** 3–6 outcome-focused bullets or a compact comparison table; concrete capabilities; docs link for depth.
- **Exclude:** exhaustive feature matrices, internal implementation details, repeated marketing claims.
- **Length/detail:** 3–6 bullets (~40–120 words); tables for real comparisons.
- **Status:** Recommended; optional for tiny utilities. **Best fit:** libraries, frameworks, apps, AI/ML, dev tools.

### 8.4 Quick Start / Getting Started
- **Purpose:** shortest reliable path to a first successful result.
- **Why:** quick-start/getting-started sections appear in 36.3% (plus usage 31.0%); install command and minimal example associations are +1.82 and +1.52. Users should not read five sections before trying the project.
- **Include:** exact prerequisites/versions; **one** recommended install command; minimal copy-pasteable example with real symbols; expected output or next action; link to fuller installation/usage.
- **Exclude:** every platform/package option, long option matrices, full API tours.
- **Length/detail:** 10–40 lines including code; must work on a clean supported environment. OS/kernel/embedded use build-and-run instead.
- **Status:** Required for libraries/SDKs/CLIs/apps/services. **Best fit:** all runnable software.

### 8.5 Logo, screenshot, GIF, or demo
- **Purpose:** show identity or product behavior.
- **Why:** screenshots 43.4%, GIF 14.3%, architecture/diagram 23.0%, no content images 27.0%. Visual-demo presence associates with +0.98 quality; applications show 61.6% screenshot prevalence. The LLM panel penalized image galleries and avatar/sponsor walls.
- **Include:** compact logo/banner (optional); one screenshot or short GIF of primary workflow (apps/GUI); link to live demo/playground; meaningful alt text (mean coverage 80.5%).
- **Exclude:** huge uncropped screenshots, sponsor/contributor avatar walls, decorative GIFs, unlabeled images.
- **Length/detail:** one strong visual or 2–3 key states; gallery via link.
- **Status:** Recommended for visual/interactive/AI/ML projects; optional for libraries/CLIs. **Best fit:** applications, games, UI frameworks, AI/ML.

### 8.6 Installation
- **Purpose:** complete, reliable setup for supported environments.
- **Why:** installation heading 54.8%, package-manager install 61.0%; yet only 60.7% of installation sections contain a code block and 33.5% of READMEs have no install command anywhere. This gap tracks weak onboarding.
- **Include:** prerequisites/versions; primary package-manager command first (npm/pip/Cargo/Go/brew/etc.); separated alternatives (Docker, source build, platform packages, CUDA/GPU/hardware); verification step if non-obvious; platform docs link.
- **Exclude:** mixing all methods in one block, dead packages, unexplained env vars/secrets, build logs.
- **Length/detail:** simple library: one command + prerequisites (or fold into Quick Start); multi-platform/service/embedded: short decision list + code per path; complex builds link BUILDING/INSTALL docs while keeping the primary path inline.
- **Status:** Recommended when more than one method/platform/prerequisite exists; otherwise merge with Quick Start. **Best fit:** libraries, CLIs, apps, frameworks, infra, embedded, OS/kernel.

### 8.7 Usage and examples
- **Purpose:** demonstrate core workflows with real, runnable code/commands.
- **Why:** usage 31.0%, examples 25.0%, code presence 75.4%, minimal example 32.9%; minimal-example quality gap 7.69 vs. 6.17. LLM panel rewarded concrete commands and penalized abstract API dumps.
- **Include:** 1–3 focused examples for the most important workflows; tagged blocks; CLI invocations with output; links to examples/docs.
- **Exclude:** full API reference pasted in, exhaustive flags, hidden prerequisites.
- **Length/detail:** each example ≤20–30 lines; beyond ~10 code blocks, move examples to docs and leave representative snippets.
- **Status:** Required unless Quick Start + docs fully cover usage. **Best fit:** libraries, frameworks, CLIs, services, AI/ML, scriptable apps.

### 8.8 Configuration
- **Purpose:** explain options that materially change behavior soon after install.
- **Why:** configuration section 19.2% and among the largest present-vs-absent quality differences (+1.09).
- **Include:** compact table of key options (name, default, purpose), env vars, config example, full-reference link, security note (no real secrets).
- **Exclude:** exhaustive option tables, internal tuning knobs, duplicate reference docs.
- **Length/detail:** 3–10 key options or a short config block.
- **Status:** Project-dependent; skip for zero-config tools. **Best fit:** apps, services, infra, AI/ML, frameworks, complex CLIs.

### 8.9 Architecture / How it works
- **Purpose:** give adopters/contributors a mental model.
- **Why:** architecture 16.9% (23.0% have an architecture/diagram signal); present-vs-absent quality difference +0.92. Most important for complex systems.
- **Include:** brief component overview, one small diagram with alt text, data/control flow, key constraints/trade-offs, link to design docs/ADRs.
- **Exclude:** large design docs, exhaustive file trees, internal history, unreadable diagrams.
- **Length/detail:** 1–3 paragraphs + one diagram/table.
- **Status:** Optional; recommended for compilers, databases, distributed systems, frameworks, ML systems. **Best fit:** complex systems.

### 8.10 Documentation hub
- **Purpose:** route readers to canonical long-form knowledge.
- **Why:** documentation section 37.4%; docs link/section 84.9%; docs presence associates with +1.57 quality. Concise docs-first READMEs are valid only when this hub is explicit and accurate.
- **Include:** 3–6 labeled links: Getting Started/Guide, API/CLI reference, tutorials/examples, migration/upgrade, FAQ/architecture.
- **Exclude:** dozens of unlabeled URLs, obsolete mirrors, duplicated docs pages.
- **Length/detail:** 3–8 bullet links.
- **Status:** Required. **Best fit:** all.

### 8.11 Development and contributing
- **Purpose:** make build/test/contribution obvious.
- **Why:** development 30.0%, contributing 51.2%, contributing info 62.9%; development/contributing sit late (median relative positions 0.56 and 0.75).
- **Include:** concise local dev setup, test command, links to CONTRIBUTING.md, Code of Conduct, issue/PR norms, architecture docs.
- **Exclude:** long style guides, full CI internals, maintainer-only notes.
- **Length/detail:** 3–10 lines or one setup/test code block + links.
- **Status:** Recommended for libraries/frameworks/tools/infra; optional for end-user apps. **Best fit:** contributor-facing projects.

### 8.12 Project status, roadmap, changelog
- **Purpose:** set expectations about maturity and direction.
- **Why:** changelog 23.5%, roadmap 5.4%. Useful for archived/early-stage projects; overused as a news feed in long READMEs criticized by the LLM panel.
- **Include:** one-line status, link to releases/CHANGELOG, high-level roadmap link; prominent archived/moved notice at top.
- **Exclude:** full release notes, dated news logs, speculative promises.
- **Length/detail:** 2–5 lines/links.
- **Status:** Optional; status notice required when archived/moved. **Best fit:** infra, frameworks, research/AI, migrating projects.

### 8.13 Security
- **Purpose:** private vulnerability reporting route and supported versions.
- **Why:** security info 18.8% (security heading 10.4%); LLM panel treated missing policy as credibility gap for servers/libraries handling untrusted input.
- **Include:** SECURITY.md link, supported versions, private reporting channel; don't ask for public disclosure.
- **Exclude:** long threat-model prose (link), marketing security claims.
- **Length/detail:** 2–4 lines.
- **Status:** Optional; strongly recommended for infrastructure, databases, network services, auth/crypto, browsers, widely deployed software. **Best fit:** security-sensitive projects.

### 8.14 License
- **Purpose:** state legal terms clearly.
- **Why:** license section 50.3%, license info 67.8%; 31.5% of final top-level sections are license; 93.8% of license sections are in the last three. Missing license info blocks adoption/trust.
- **Include:** license name + link to LICENSE; dual licensing/usage restrictions if relevant.
- **Exclude:** full license text pasted in README.
- **Length/detail:** 1–2 lines.
- **Status:** Required. **Best fit:** all open-source projects.

### 8.15 Citation, acknowledgements, sponsors
- **Purpose:** credit contributors/upstreams, support academic reuse, acknowledge funding.
- **Why:** acknowledgements 27.9%, citation info 8.7%; the LLM panel criticized oversized sponsor/backer walls before setup.
- **Include:** CITATION.cff/BibTeX for research software; concise acknowledgement; sponsors as link/dedicated file.
- **Exclude:** sponsor logo walls, donation promos in opening screen, long name lists.
- **Length/detail:** a few lines/links.
- **Status:** Optional; citation recommended for research/AI/scientific software. **Best fit:** AI/ML, scientific, community projects.

---

## 9. Project-type-specific recommendations

Universal core: **title + concise value proposition + install/quick-start + minimal example + docs link + license**. What changes is emphasis and which optional sections become essential. Category sample sizes vary; interpret small groups cautiously (Measured).

### 9.1 Libraries and SDKs (framework/library category: 996 repos; mean quality 6.54; mean words 1,385 / median 696)
- **Essential:** package-manager install command, minimal API example, API/reference docs link, supported versions/platforms, license, contributing.
- **Patterns (Measured):** install command 66.2%, quickstart/usage 57.8%, minimal example 38.1%, docs link/section 86.7%, screenshots 27.9%, TOC 14.7%, badges 79.5%. Concise READMEs are common (median 696 words); docs-first is appropriate.
- **Guidance:** skip logo/screenshot unless visual; keep Quick Start tiny; include a compatibility table where non-obvious; link API docs instead of pasting reference.

### 9.2 Frameworks (project type framework: 451 repos; mean quality 6.56; mean 1,235 words; within framework/library category above)
- **Essential:** mental model (“what it is / when to use it”), docs/guide hub, minimal working app/snippet or official starter, core concepts, compatibility/migration links.
- **Docs-first pattern:** a concise README with one-command quick start (or direct getting-started link), explainer, and docs/API/examples links works well (Vite, Django, Flutter). The LLM panel rated such pages higher than the structural score.
- **Guidance:** include a short “core ideas” section or link; avoid duplicating tutorials. Architecture when the framework has a distinctive runtime/model.

### 9.3 Applications and desktop software (916 repos; mean quality 6.45; mean 1,570 / median 918 words; screenshots 61.6%)
- **Essential:** screenshot/GIF of core UI, per-platform download/install paths (store, releases, package manager, Docker), platform requirements, first-run path, privacy/data notes, security/troubleshooting as relevant.
- **Patterns (Measured):** screenshots 61.6%, install command 57.1%, quickstart/usage 47.9%, minimal example only 18.7% (often replaced by download/demo), docs 81.0%, TOC 19.0%, badges 75.0%.
- **Guidance:** lead with one strong screenshot/demo; clearly list supported platforms; link releases for binaries; state retired/moved status prominently; avoid sponsor/update logs at top.

### 9.4 CLI tools and developer tools (developer tools/CLI: 547 repos; mean quality 6.80; mean 2,090 / median 1,061 words)
- **Essential:** install command (brew/npm/cargo/go/scoop/apt/install script), copy-pasteable CLI example with expected output, command/flag overview or `--help` link, shell/platform compatibility, configuration if needed.
- **Patterns (Measured):** install command 69.5%, quickstart/usage 60.2%, minimal example 38.2%, TOC 25.4%, screenshots 47.0%, docs 83.7%. CLI tools average longer than libraries (median 1,061).
- **Guidance:** use `bash`/`sh` blocks (most common: 1,488/519 docs), show realistic invocation + output, link exhaustive flags. Use TOC for long command/config sections.

### 9.5 Backend services and APIs (project type backend/API service: 141 repos; mean quality 6.93; mean 2,320 words)
- **Essential:** architecture/request-flow overview, API reference link (OpenAPI/Swagger), local quick start (Docker/package), environment/config table, deployment notes, auth/security, license.
- **Patterns (Measured):** Docker used by 12.9% of all qualifying READMEs; infrastructure/DevOps docs 92.0%; docs 83–85% in service-heavy categories. Backend/API READMEs are longer and score above average.
- **Guidance:** show a minimal request/response or `curl` example, link full API docs, include a compact config table, state auth and data handling. Avoid pasting full endpoint lists.

### 9.6 Infrastructure and DevOps (infra/DevOps category: 138 repos; mean 6.69; mean 1,535 / median 842 words)
- **Essential:** prerequisites (cloud/CLI/version), install/bootstrap, safe quick start (plan/dry-run), deployment path, configuration/env vars, permissions/security, supported providers, cleanup/rollback.
- **Patterns (Measured):** docs link/section 92.0%, quickstart/usage 67.4%, install command 56.5%, minimal example 31.2%, screenshots 37.0%, badges 79.7%, TOC 15.2%.
- **Guidance:** show shortest successful deployment/run path (Docker/Helm/CLI), separate dev/prod, include cleanup/rollback if destructive, use tables for options; security policy matters.

### 9.7 AI and machine-learning projects (642 repos; mean quality 7.18; mean 2,287 / median 1,639 words)
- **Essential:** installation (pip/package or CUDA/GPU/container), hardware/software prerequisites, model/dataset/checkpoint links, minimal inference example, training/fine-tuning or evaluation entry point, license (model/data terms), citation, limitations/responsible use.
- **Patterns (Measured):** install command 85.1%, quickstart/usage 72.1%, minimal example 44.7%, docs 86.0%, screenshots 51.3%, badges 73.2%, TOC 24.5%, prerequisites 52.5% overall, models/data sections 17.5%.
- **Guidance:** state RAM/VRAM/GPU requirements plainly; separate inference/training/evaluation; link model cards/datasets; one runnable inference snippet with expected output; cite the paper/model. Avoid hype and unreproducible leaderboard claims. LLM panel valued concrete commands and penalized promotional clutter.

### 9.8 Embedded systems and hardware (20 repos; mean 5.64; mean 1,501 / median 961 words; small n)
- **Essential:** supported boards/revisions table, toolchain/prerequisites, build and flash commands, wiring/pinout notes, verification step, configuration, power/safety warnings, firmware/software version compatibility, license, docs.
- **Patterns (Measured):** install command 30.0%, quickstart 25.0%, screenshots 30.0%, docs 100%, TOC 20.0%, badges 65.0%. The build/flash workflow dominates; package managers are less relevant.
- **Guidance:** show supported hardware before software steps; one build/flash block per main path; hardware table; safety/bricking warnings; a captioned board photo or pinout diagram helps. Interpret numbers as directional (n=20).

### 9.9 OS/kernel, compilers, databases, networking, security, science

- **OS / kernel (26 repos; mean 5.70; 1,086/506 words):** concise docs-first/build-first READMEs. Lead with project scope, supported targets, toolchain requirements, build and boot/run path, source layout, docs hub; link governance/license/security. Avoid pasting a handbook (Linux, Proton-style concision). Patterns: install command 34.6%, quickstart 30.8%, screenshots 23.1%, TOC 3.8%, docs 84.6%.
- **Language / compiler (75 repos; mean 6.05; 1,105/648 words):** concise READMEs that link language tour/getting-started, spec/reference, playground, install/build path, contributor setup. Patterns: install command 53.3%, quickstart 38.7%, minimal example 18.7%, screenshots 8.0%, docs 86.7%.
- **Database / storage (112 repos; mean 6.84; 1,514/1,016 words):** architecture, quick start (Docker/package), client example, configuration, backup/restore, security, performance/benchmarks with methodology, docs. Patterns: install command 68.8%, quickstart 66.1%, docs 91.1%, TOC 20.5%, screenshots 26.8%.
- **Networking / distributed systems (121 repos; mean 6.29; 1,609/846 words):** architecture/diagram, topology/deployment, minimal config/run, security, compatibility, docs. Patterns: install command 57.0%, quickstart 60.3%, screenshots 25.6%, TOC 13.2%.
- **Security / cryptography (142 repos; mean 6.83; 1,701/878 words):** scope/threat model, ethical/legal use note, install, usage example, security policy, docs. Patterns: install command 70.4%, quickstart 62.0%, screenshots 45.8%, badges 81.0%, docs 83.1%. Avoid unverifiable claims.
- **Scientific / engineering (20 repos; mean 6.97; 1,686/956 words):** citation, install (scientific stack/GPU), minimal reproducible example, data/method notes, license, docs. Patterns: install command 65.0%, quickstart 70.0%, docs 100%, screenshots 25.0%.
- **Game engines/games (36 repos; mean 6.40; 1,077/767 words):** screenshots/GIFs for apps/games; install/build/run paths; assets/licensing; engine/plugin integration; examples. Patterns: screenshots 44.4%, install command 52.8%, quickstart 44.4%, minimal example 13.9%.
- **Robotics / automation (15 repos; mean 6.48; 1,394/1,205 words):** hardware/simulation prerequisites, install, runnable demo, configuration/calibration, safety notes, docs. Small n; directional.

### 9.10 Size/complexity adjustment
- **Small utilities / single-purpose libraries:** 250–800 words can be excellent: title + lead + install + one example + API/docs link + license. No TOC or architecture needed.
- **Mid-size tools/frameworks/apps:** 800–2,000 words: Quick Start + features + only the useful optional sections + docs hub + contributing/license. TOC when >6–8 sections.
- **Platforms/complex systems:** 1,500–4,000+ words or concise README + deep docs; architecture, configuration, deployment, compatibility, security, and documentation hub matter more than volume. Externalize long reference material; use collapsible sections for optional detail.

---

## 10. Writing and formatting standards

### 10.1 Titles, headings, and hierarchy
- One H1 project name; H2 for main sections; H3 for subsections. Don't skip levels (19.3% do) or use duplicate H1s accidentally (11.3%). Most READMEs stay within depth 2–4 (91.0% of qualifying; Measured).
- Keep headings short and specific: "Quick Start", "Installation", "Usage", "Configuration", "Architecture", "Documentation", "Contributing", "License". Avoid "Misc", "Stuff", "More".
- Use consistent title/sentence case.

### 10.2 Prose tone and voice
- Write the opening like you would explain it to another developer: what it is, who it is for, what problem it removes.
- Avoid hype and filler: "revolutionary", "blazingly fast", "world-class", "cutting-edge", "effortless", "seamless", "robust", "next-generation", "unlock", "empower", "supercharge", "reimagine", "not just X but Y", "in today's fast-paced world". The parser finds such phrases; the LLM panel repeatedly penalized promotional tone.
- State facts and limits plainly: "Requires Python 3.11+", "Linux and macOS; Windows is untested", "Experimental: APIs may change." Honest constraints build trust.
- Prefer active voice and imperative instructions: "Run …", "Set …", "Open …".
- Non-English READMEs are legitimate (≈10.3% non-English/other guesses; Measured). Don't treat language as a defect; link translations near the top where useful.
- Keep paragraphs short (1–4 sentences); vary sentence length naturally.

### 10.3 Code blocks and examples
- Fence every code block and tag the language (`bash`, `sh`, `python`, `js`, `ts`, `json`, `yaml`, `c`). 31.9% leave at least one block untagged (Measured).
- Use `bash`/`sh` for commands (1,488/519 READMEs; most common). Separate commands from expected output (`text` block).
- Include imports/config/inputs; use realistic placeholders (`YOUR_API_KEY`, `localhost:8000`) rather than fake secrets.
- Keep examples runnable and current; link long API tours rather than pasting them.

### 10.4 Badges, logos, and visual assets
- Badges: 2–6 purposeful ones is the evidence-supported range; median is 4; 11.4% have 8+ header badges. Keep release/version, CI, license, and major runtime/platform/registry badges; drop vanity/duplicate/sponsor badges.
- Logo/banner: optional; keep compact so the value proposition stays visible. Use alt text.
- Screenshots/GIFs: for visual/interactive projects, one core-workflow visual or a short captioned set; compress images; avoid tall uncaptioned screenshots.
- Architecture diagrams: one readable diagram, alt text, caption, link to high-res/deeper docs.
- Tables: good for compatibility/options/comparisons (38.5% use them; association +0.93). Keep them narrow/mobile-friendly; move giant matrices to docs.

### 10.5 Links and navigation
- Link canonical docs, API reference, examples, changelog/releases, contributing, security, license. Median 23 external links; avoid unlabeled link dumps.
- TOC for >~1,000 words or >6–8 top-level sections: only 19.4% overall, 33.8% of 1,000+-word docs have one. A short bullet TOC or GitHub outline is enough.
- `<details>` (14.7%) for optional depth (FAQ, long compatibility lists), never for essential install/usage.
- Use relative links for repo files (CONTRIBUTING.md, LICENSE, docs/) and full URLs for external sites; verify before publishing.

### 10.6 Emoji, decoration, and HTML
- Emoji: 43.9% use at least one (Measured). A few section markers are fine if the community does it; avoid emoji-heavy release/news logs and headings before setup. The LLM panel penalized emoji-heavy promotional blocks.
- HTML is common (83.9%; 46.5% centered headers), mostly for logos/badges. Prefer Markdown for structure and plain-text readability; avoid `<font>` tags, deep nested divs, and huge inline HTML tables.
- Check mobile rendering and dark mode when using centered HTML/images.

### 10.7 Section length and scannability
- Lead with 20–120 words. Keep most sections under ~800–1,000 words; if a section passes ~1,500 words, split or move detail to docs.
- Prefer bullets and compact tables for parallel items; one idea per paragraph; put decision-critical information early.

### 10.8 Sounding human, not generated
The full guide is [`../templates/HUMAN_VOICE_GUIDE.md`](../templates/HUMAN_VOICE_GUIDE.md). The essentials:

- **Lead with the work.** Skip "Welcome to…" and "In today's fast-paced world…". "Acme turns Figma frames into React components" beats three lines of positioning.
- **Replace adjectives with specifics.** Use commands, versions, numbers, or delete the claim. Remove "blazingly fast", "seamless", "robust", "production-ready", "world-class", "next-generation", "unlock", "empower", "supercharge".
- **Vary rhythm.** Real READMEs are uneven: one section is two sentences, another needs a table. Avoid three-item lists everywhere, bold-led bullets for every thought, or an em dash in every sentence. Bold only UI labels, warnings, or key terms.
- **Echo the maintainer's voice.** Use "you" for instructions, "we" only for real maintainer actions, contractions naturally, and honest limits.
- **Let commands and outputs speak.** Real invocations and responses are more convincing than promises.
- **Keep status and history honest.** Archived/moved/beta notices belong at the top; dated news and sponsor appeals belong elsewhere.

### 10.9 Choose a version and project-type template

| Axis | Options | When to use |
|---|---|---|
| Version | [`minimal`](../templates/versions/minimal.md), [`standard`](../templates/versions/standard.md), [`full`](../templates/versions/full.md) | Small/docs-first tool; default for most repos; complex multi-component system |
| Project type | [`library/SDK`](../templates/project-types/library-sdk.md), [`framework`](../templates/project-types/framework.md), [`CLI`](../templates/project-types/cli.md), [`application`](../templates/project-types/application.md), [`backend/API`](../templates/project-types/backend-api.md), [`infra/DevOps`](../templates/project-types/infra-devtools.md), [`AI/ML`](../templates/project-types/ai-ml.md), [`embedded/hardware`](../templates/project-types/embedded-hardware.md), [`OS/kernel`](../templates/project-types/os-kernel.md) | Start from closest project type, then trim |

[`../README_TEMPLATE.md`](../README_TEMPLATE.md) is the standard version.

---

## 11. Common mistakes to avoid

All prevalence figures are Measured; examples are from the audited dataset (LLM-panel examples labeled).

1. **Pointer/stub READMEs.** 37 qualifying READMEs (0.96%; 11 in the top 1,000) are <40 words/≤1 heading—e.g., `vercel/next.js`, `colinhacks/zod`, `TeamNewPipe/NewPipe`, `directus/directus`, `PaddlePaddle/PaddleDetection`, `Chainlit/chainlit`, `marko-js/marko`, `apollographql/apollo-server`. Fix: real overview, quick start, docs hub, license.
2. **Installation heading without commands.** Only 60.7% of READMEs with an installation heading have code in that section; 33.5% of all qualifying READMEs have no install command anywhere. Fix: put a copy-pasteable install command directly under the heading.
3. **No runnable example.** 24.6% have zero code blocks; 67.1% lack a minimal example. Fix: one short complete quick-start example.
4. **Missing documentation route.** 15.1% lack a docs link or documentation section. Fix: label Getting Started, API/CLI reference, examples, guides.
5. **Long README without navigation.** 66.2% of 1,000+-word READMEs lack a TOC; only 19.4% overall have one. Fix: short TOC or `<details>` outline.
6. **Badge walls and sponsor clutter.** 11.4% have 8+ header badges; badge counts reach 422; LLM panel flagged sponsor/backer logo walls (`webpack/webpack`, `openclaw/openclaw`, `hugohe3/ppt-master`). Fix: 2–6 meaningful badges; move sponsor logos to a dedicated file/docs.
7. **Promotional/news monoliths.** LLM panel penalized release-news/sponsor-heavy leads (`9001/copyparty`, `microsoft/qlib`, `OpenBMB/ChatDev`, `banana-slides`). Fix: stable overview + release link; remove dated news.
8. **Missing license or trust signals.** 32.2% lack license info; 37.1% lack contributing info; 81.2% lack security info. Fix: license + link; contributing guide for contributor-facing projects; security policy for security-sensitive software.
9. **Unstructured headings.** 19.3% skip levels; 11.3% have multiple H1s. Fix: H1 title, H2 sections, H3 subsections.
10. **Untagged code and raw HTML clutter.** 31.9% have untagged code blocks; raw `<font>`/div-heavy pages appear among weak examples (`alibaba/p3c`). Fix: tag every block; use Markdown structure.
11. **Visuals that do not show the product.** 27.0% have no content images—even some apps/UI tools—while others have avatar/contributor walls. Fix: one captioned screenshot/GIF for visual projects; avoid decorative image walls.
12. **Missing category essentials.** Libraries: API/docs link, supported versions. CLIs: install + example with output. Applications: screenshot/download/platform requirements. AI/ML: hardware notes, model/dataset links, inference snippet, citation. Embedded: board support, toolchain, flash/verify, safety. OS/kernel: build/boot path and docs hub.
13. **Archived/moved notices without a successor path.** Some READMEs are only "removed"/"moved" notices (`zzzgydi/clash-verge`, `lencx/ChatGPT`, `redpanda` sample). State the successor URL prominently on line one.

---

## 12. Final recommended README blueprint

### 12.1 Minimal universal blueprint (small libraries, CLIs, simple tools)

````markdown
# Project Name

**One-sentence value proposition: what it is, who it is for, and why it matters.**

[2–4 sentences: the problem, approach, and scope boundary.]

## Features
- **[Capability]** — [practical value].
- **[Capability]** — [practical value].
- **[Capability]** — [practical value].

## Quick Start
### Prerequisites
- [Runtime/OS] [minimum version]

### Install
```bash
[package-manager install command]
```

### Example
```[language]
[Minimal runnable example.]
```
[Expected result or next step. See the [documentation](docs-url) for guides and API reference.]

## Usage
[Core workflow examples or link to examples; 2–3 focused snippets.]

## Documentation
- [Getting Started](url)
- [API / CLI Reference](url)
- [Examples](url)

## Contributing
[Short dev/test setup or link to CONTRIBUTING.md.]

## License
[License Name](LICENSE)
````

### 12.2 Expanded blueprint (frameworks, services, AI/ML, visual apps, complex systems)

````markdown
# Project Name
[2–6 decision-relevant badges]

[Optional compact logo/banner]

**Value proposition**

## Overview / Why
[Problem, audience, value, scope; 20–120 words.]

## Features
[3–6 outcome-focused bullets or small comparison table.]

## Quick Start
[Prerequisites → one install command → minimal runnable example → expected result → docs link.]

[Optional screenshot/GIF/architecture diagram with alt text and caption.]

## Installation
[Primary package/container path; clearly separated platform/source/hardware alternatives; prerequisites.]

## Usage / Examples
[2–4 core workflows with language-tagged blocks; link to examples/docs.]

## Configuration
[Compact table of key options/env vars; link to full reference.]

## Architecture / How it works
[Brief component/data-flow model + one diagram for complex systems; link to design docs.]

## Documentation
[Getting Started, API/CLI reference, guides, tutorials, migration, FAQ.]

## Development / Contributing
[Local setup + test command + CONTRIBUTING/Code of Conduct links.]

## Project status / Roadmap / Changelog
[Status, releases/changelog link, high-level roadmap link.]

## Security
[Private vulnerability-reporting route / SECURITY.md link, supported versions.]

## License
[License Name](LICENSE)

## Citation / Acknowledgements
[CITATION.cff or BibTeX; concise credits.]
````

### 12.3 Non-negotiable checklist

- [ ] Project name/title visible immediately; one-sentence value proposition in plain language.
- [ ] Overview explains problem, audience, value, and scope in ~20–120 words.
- [ ] For runnable software: one minimal prerequisites → install → example path; commands copy-pasteable and language-tagged.
- [ ] Clear docs hub with labeled links; README does not duplicate full docs.
- [ ] 2–6 purposeful badges; no badge/sponsor wall in the opening screen.
- [ ] Headings follow H1 → H2 → H3; no skipped levels or accidental duplicate H1s.
- [ ] TOC for long READMEs (>~1,000 words or >6–8 sections); `<details>` only for optional depth.
- [ ] Visual proof for visual/complex projects; alt text and concise captions; no decorative image walls.
- [ ] License stated/linked; contributing/security linked when relevant.
- [ ] Facts, versions, platform constraints, and status stated precisely; no hype or unsupported claims.
- [ ] Externalize detail; keep the README readable on GitHub desktop and mobile.
- [ ] Read it aloud: it sounds like a maintainer, not a brochure.

---

## 13. Research limitations

1. **Star snapshot and 5,000 cap.** Discovery is a 2026-12-19/20 UTC GitHub Search snapshot. The 5,000-repo pool is the top slice of a 5,260-repo >11,000-star superset; cutoff 11,416 stars; 260 lower-star repos (boundary 11,401–11,411) were intentionally discarded to honor the 5,000 cap. Live stars change.
2. **Eligibility judgment.** Excluding educational collections, awesome/curated lists, data/resource collections, prompt/config collections, docs-only repos, and redundant forks requires expert judgment across 5,000 candidates. Sixteen overrides, 30 low-confidence includes, and 12 low-confidence excludes are documented; borderline categories (icon/asset libraries, agent skills, official mirrors vs. redundant forks, educational code) remain subjective.
3. **Landing README semantics.** GitHub's `/readme` endpoint returns the preferred root README; monorepo pointer READMEs are analyzed as-is, package-level READMEs are not substituted.
4. **Heuristic parsing.** Section classification, install-command regexes, badge/image detection, docs-link detection, and language guesses are approximate. 97.9% of qualifying READMEs are Markdown; RST/AsciiDoc conversion handles common syntax.
5. **Automated rubric circularity.** Quality scores partly encode the structural signals used in prevalence associations; strong feature-quality differences are convergent evidence, not independent causal estimates. The rubric over-credits some long/promotional pages and under-credits docs-first or visual pages.
6. **LLM calibration scope.** 264 stratified READMEs were blindly reviewed (120 top-1,000, 96 ranks 1,001–1,849, 48 ranks 1,850–3,871); the remaining 3,607 qualifying READMEs were structurally/automatically scored without blind LLM review. LLM reviewers can be generous, inconsistent, or miss factual errors; their scores are calibration/insight, not ground truth.
7. **Missing READMEs.** Three candidates returned HTTP 404; all three were excluded as non-qualifying, so no qualifying README is missing.
8. **No outcome data or causal claims.** Stars are not a quality/adoption metric; no downloads, issue-response, contributor-growth, or user-success outcomes were measured. Associations are not evidence that a pattern causes more stars or better software.
9. **Small category samples.** OS/kernel (26), embedded/hardware (20), scientific (20), robotics (15), game (36), API/SDK (41) are directional; large groups (framework/library 996, application 916, AI/ML 642) are more reliable.

---

## 14. Sources and repository references

- **Raw data and artifacts:** aggregate summaries in `../data/`, charts in `charts/`, templates in `../templates/`, and pipeline scripts in `../scripts/`. The full raw README corpus and intermediate working files are not redistributed in this public repo; they are reproducible with the scripts and a GitHub token.
- **Canonical analysis files:** `../data/structural_analysis.json` (qualifying scope), `../data/quality_scores_all_summary.json`, `../data/category_analysis.json`, `../data/scope_comparison.json`, `../data/validation_report.json`.
- **Companion documents:** [`../README_TEMPLATE.md`](../README_TEMPLATE.md), [`../templates/README.md`](../templates/README.md), [`../templates/HUMAN_VOICE_GUIDE.md`](../templates/HUMAN_VOICE_GUIDE.md), [`README_RESEARCH_REPORT.md`](README_RESEARCH_REPORT.md), [`README_RESEARCH_METHODOLOGY.md`](README_RESEARCH_METHODOLOGY.md).
- **External data source:** GitHub REST Search/Repository APIs and `raw.githubusercontent.com`, accessed 2026-12-19–20 UTC; GitHub API documentation was consulted for search pagination and README/metadata limits.

**Representative strong READMEs (verified automated scores; LLM notes where relevant):**

| Repository | Auto score | What it demonstrates |
|---|---:|---|
| [`huggingface/speech-to-speech`](https://github.com/huggingface/speech-to-speech) | 9.47 | New top-scoring README: clear pipeline positioning, setup, runnable usage, docs |
| [`Tracer-Cloud/opensre`](https://github.com/Tracer-Cloud/opensre) | 9.41 | Strong onboarding + docs in new qualifying pool |
| [`libracoder/kiri`](https://github.com/libracoder/kiri) | 9.40 | Clear library/tool README |
| [`realm/SwiftLint`](https://github.com/realm/SwiftLint) | 9.37 | Mature tool README: install rules, usage, configuration, docs |
| [`expressjs/express`](https://github.com/expressjs/express) | 9.21 | Concise positioning, install, immediate API example, docs hub |
| [`sharkdp/bat`](https://github.com/sharkdp/bat) | 9.16 | CLI install matrix, commands, examples, docs |
| [`OpenBMB/VoxCPM`](https://github.com/OpenBMB/VoxCPM) | 9.14 | AI/ML install + inference example + model/usage details |
| [`react-grid-layout/react-grid-layout`](https://github.com/react-grid-layout/react-grid-layout) | 9.13 | Framework/library install, example, docs, API orientation |
| [`pyenv/pyenv`](https://github.com/pyenv/pyenv) | 8.99 | Install paths, usage commands, docs, contributor context |
| [`opendataloader-project/opendataloader-pdf`](https://github.com/opendataloader-project/opendataloader-pdf) | 8.99 | Install, three-line example, prerequisites, capability/benchmark tables |
| [`GoogleChrome/lighthouse`](https://github.com/GoogleChrome/lighthouse) | 8.95 | TOC, multiple usage paths, prerequisites, CLI details |
| [`crewAIInc/crewAI`](https://github.com/crewAIInc/crewAI) | 8.95 | Clear positioning, install, quick example, docs |
| [`ggml-org/whisper.cpp`](https://github.com/ggml-org/whisper.cpp) | 8.94 | Install/build, model download, runnable commands |
| [`redis/redis`](https://github.com/redis/redis) | 8.97 | Mature project: concise overview, build/install, docs, contribution |
| [`immutable-js/immutable-js`](https://github.com/immutable-js/immutable-js) | 8.89 | TOC, multiple install commands, runnable Map/browser examples |
| [`zeroclaw-labs/zeroclaw`](https://github.com/zeroclaw-labs/zeroclaw) | 8.87 | Installer, quick-start commands, configuration and docs |
| [`zeromicro/go-zero`](https://github.com/zeromicro/go-zero) | 8.84 | Diagrams, install, code-generation quick start |
| [`vitejs/vite`](https://github.com/vitejs/vite) | 5.24 (LLM 7.21) | Concise docs-first library/framework README; shows limits of structural rubric |

**Representative weak patterns (not necessarily low-star):**

| Pattern | Example repositories |
|---|---|
| Pointer/stub README | `vercel/next.js` (1.41), `colinhacks/zod`, `tokio-rs/axum`, `directus/directus`, `biomejs/biome`, `PaddlePaddle/PaddleDetection` (1.40), `Chainlit/chainlit` |
| Promotional/news/sponsor-heavy long README (LLM penalized) | `9001/copyparty`, `microsoft/qlib`, `OpenBMB/ChatDev`, `hugohe3/ppt-master`, `tt-a1i/archify`, `banana-slides` |
| Visual showcase under-credited by structural rubric | `flatpickr` (auto 3.52, LLM 6.49), `g-helper` (auto 5.11, LLM 7.29) |
| Thin landing pages for apps | `JunkFood02/Seal`, `alibaba/p3c`, `mantinedev/mantine` |

*All repository references were verified against collected metadata and raw READMEs. Scores are automated rubric outputs unless an LLM score is explicitly noted; aggregate evidence is in `../data/quality_scores_all_summary.json` and the per-repository working scores are reproducible with the scripts.*
