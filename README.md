# Human README

<p align="center">
  <a href="#what-is-it"><img alt="Status: v1.0" src="https://img.shields.io/badge/Status-v1.0-bf8700?style=flat-square"></a>
  <a href="#what-the-data-says"><img alt="Repositories: 5,000" src="https://img.shields.io/badge/Repositories-5%2C000-0969da?style=flat-square"></a>
  <a href="#what-the-data-says"><img alt="Qualifying: 3,871" src="https://img.shields.io/badge/Qualifying-3%2C871-6639ba?style=flat-square"></a>
  <a href="#license"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-1a7f37?style=flat-square"></a>
</p>

Tired of AI slop in GitHub READMEs? Same. I wanted to see what the repositories people actually star do instead.

So I pulled the top 5,000 public repos on GitHub by stars, grabbed their READMEs, and threw out the ones that weren't real software projects: awesome lists, tutorials, book collections, prompt packs, profile pages. That left 3,871 repositories. I parsed all 4,997 READMEs, scored them, and had four subagents blind-review 264 of them so I wasn't only trusting my own rubric.

This repo is what came out of it: the guide, the templates, the charts, the data, and the scripts.

## What is it

A practical guide and a set of templates for writing READMEs that sound like a maintainer wrote them. The advice comes from the data, not from a list of rules somebody made up.

It's also not a promise that adding a badge or a heading gets you stars. Stars and README quality barely correlate at all (`r = 0.068`). That was probably the most useful thing I learned.

If you're here to write a README right now, skip the research and open [`templates/README.md`](templates/README.md). If you want to know why the templates look the way they do, read [`docs/README_BEST_PRACTICES.md`](docs/README_BEST_PRACTICES.md).

## Start here

- **Need a template?** [`templates/README.md`](templates/README.md) helps you pick a size and project type. The default is [`README_TEMPLATE.md`](README_TEMPLATE.md).
- **Want the full guide?** [`docs/README_BEST_PRACTICES.md`](docs/README_BEST_PRACTICES.md) covers every section, project type, and common mistake.
- **Want your writing to sound less like AI?** [`templates/HUMAN_VOICE_GUIDE.md`](templates/HUMAN_VOICE_GUIDE.md).
- **Want the numbers and charts?** [`docs/README_RESEARCH_REPORT.md`](docs/README_RESEARCH_REPORT.md) and [`data/README.md`](data/README.md).
- **Want to rerun the study?** [`docs/README_RESEARCH_METHODOLOGY.md`](docs/README_RESEARCH_METHODOLOGY.md) has the method and run order.

## Templates

There are three sizes: [`minimal`](templates/versions/minimal.md) for small libraries, CLIs, or projects with a full docs site; [`standard`](templates/versions/standard.md) for most repos; and [`full`](templates/versions/full.md) for platforms, services, and apps that need architecture or deployment notes.

Then there are nine project-type versions:

- [Library / SDK](templates/project-types/library-sdk.md)
- [Framework](templates/project-types/framework.md)
- [CLI tool](templates/project-types/cli.md)
- [Application / desktop app](templates/project-types/application.md)
- [Backend service / API](templates/project-types/backend-api.md)
- [Infrastructure / DevOps](templates/project-types/infra-devtools.md)
- [AI / ML](templates/project-types/ai-ml.md)
- [Embedded / hardware](templates/project-types/embedded-hardware.md)
- [OS / kernel](templates/project-types/os-kernel.md)

They all follow the same idea: say what the project is, show a command and an example early, keep optional sections optional, and delete anything that doesn't help a reader.

## What the data says

- The median qualifying README is 976 words. About half are under 1,000. Only 6.4% pass 5,000, and longer doesn't automatically mean better.
- An install command is the strongest onboarding signal I found: 7.28/10 with one, 5.46 without. A minimal example is 7.69 vs. 6.17.
- Only 19.4% of READMEs have a table of contents. Among the ones over 1,000 words, 66.2% don't. That's a lot of scrolling.
- 76.4% use badges. The median is 4, and quality stops improving after about 5. 11.4% open with eight or more in the header. That's not a personality.
- The automated rubric overrated long promo pages and underrated some docs-first and visual pages. The blind LLM reviews caught that, which is why the guide treats the numbers as evidence and not as a formula.

## What's in the repo

```text
.
├── README.md                     # this file
├── README_TEMPLATE.md            # standard template
├── LICENSE
├── docs/
│   ├── README_BEST_PRACTICES.md
│   ├── README_RESEARCH_REPORT.md
│   ├── README_RESEARCH_METHODOLOGY.md
│   └── charts/                   # 11 charts used in the report
├── templates/
│   ├── README.md                 # template chooser
│   ├── HUMAN_VOICE_GUIDE.md
│   ├── versions/                 # minimal, standard, full
│   └── project-types/            # 9 project-type templates
├── data/                         # aggregate JSON/CSV summaries and validation
└── scripts/                      # pipeline used to collect and analyze the data
```

## What's not here

The raw README corpus isn't in this repo. It's about 260 MB of third-party text spread across 5,000 folders, and one security-tool README trips Windows Defender when everything gets bundled into one file. Not worth shipping.

The aggregate summaries are in [`data/`](data/README.md), and the scripts can rebuild the working dataset from GitHub. When you run the pipeline, it writes to `manifest/`, `raw_readmes/`, `datasets/`, `analysis/`, and `agent_outputs/`; those folders are ignored by git.

## Reproducing it

You'll need Python 3.13 and a logged-in GitHub CLI:

```bash
pip install requests pandas numpy matplotlib tqdm markdown-it-py
gh auth login
```

The scripts read the token with `gh auth token` at runtime and never save it. The exact run order is in [`docs/README_RESEARCH_METHODOLOGY.md`](docs/README_RESEARCH_METHODOLOGY.md#11-reproducibility).

## Contributing

If a number looks wrong, open an issue. If a template has a bad habit in it, send a PR. Feedback from people who maintain embedded/hardware, OS/kernel, robotics, or scientific software would be especially useful, since those categories have small samples here.

## License

[MIT](LICENSE). Use the templates however you want; attribution isn't required.
