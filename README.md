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

A guide and a set of README templates based on what those 3,871 projects actually do. Not a checklist somebody invented. The templates are written to sound like a maintainer, not a landing page.

One thing I didn't expect: stars and README quality barely correlate (`r = 0.068`). A nice README won't magically get your repo starred. It will help the right person understand your project faster, which is a more realistic thing to aim for.

If you want to write a README right now, go to [`templates/README.md`](templates/README.md). If you want to know why the templates look the way they do, read [`docs/README_BEST_PRACTICES.md`](docs/README_BEST_PRACTICES.md).

## Templates

Three sizes live in `templates/versions`: [`minimal`](templates/versions/minimal.md) for small libraries, CLIs, or projects with a full docs site; [`standard`](templates/versions/standard.md) for most repos; and [`full`](templates/versions/full.md) for platforms, services, and apps that need architecture or deployment notes. The root [`README_TEMPLATE.md`](README_TEMPLATE.md) is the standard one.

The project-specific versions are in `templates/project-types`: [library/SDK](templates/project-types/library-sdk.md), [framework](templates/project-types/framework.md), [CLI](templates/project-types/cli.md), [desktop app](templates/project-types/application.md), [backend/API](templates/project-types/backend-api.md), [infra/DevOps](templates/project-types/infra-devtools.md), [AI/ML](templates/project-types/ai-ml.md), [embedded/hardware](templates/project-types/embedded-hardware.md), and [OS/kernel](templates/project-types/os-kernel.md).

The idea is simple: explain what the project is, show a command and an example early, and leave out the rest. If you want the longer version of that, [`templates/HUMAN_VOICE_GUIDE.md`](templates/HUMAN_VOICE_GUIDE.md) covers the wording side.

## What the data says

The median qualifying README is 976 words. About half are under 1,000; only 6.4% go past 5,000. Longer didn't score better once a page got past roughly 600–1,000 words.

Install commands mattered most. READMEs with one averaged 7.28/10 against 5.46 without; a minimal example averaged 7.69 vs. 6.17. Only 19.4% of READMEs had a table of contents, and 66.2% of the ones over 1,000 words didn't.

Badges were everywhere (76.4%), median four per README. Quality stopped improving after about five, and 11.4% opened with eight or more in the header. The blind reviewers also caught places where my rubric was wrong: it liked long promo pages too much and some docs-first or visual pages too little. The guide says that out loud.

Full numbers and charts are in [`docs/README_RESEARCH_REPORT.md`](docs/README_RESEARCH_REPORT.md), with the raw summaries in [`data/`](data/README.md).

## What's in the repo

`templates/` has the chooser, the voice guide, three size versions, and nine project-type templates. `docs/` has the best-practices guide, the research report, the methodology, and the charts. `data/` has aggregate JSON and CSV summaries if you want to check the numbers without running anything. `scripts/` is the pipeline that collected and analyzed the READMEs.

## What's not here

The raw README corpus isn't in this repo. It's about 260 MB of third-party text spread across 5,000 folders, and one security-tool README tripped Windows Defender when I bundled everything into one file. Not worth shipping.

If you run the scripts, they'll recreate `manifest/`, `raw_readmes/`, `datasets/`, `analysis/`, and `agent_outputs/` locally. Git ignores those folders.

## Reproducing it

You'll need Python 3.13 and a logged-in GitHub CLI:

```bash
pip install requests pandas numpy matplotlib tqdm markdown-it-py
gh auth login
```

The scripts call `gh auth token` when they need it and never write the token anywhere. The run order is in [`docs/README_RESEARCH_METHODOLOGY.md`](docs/README_RESEARCH_METHODOLOGY.md#11-reproducibility).

## Contributing

Open an issue if a number looks off or a template has a bad habit in it. PRs are welcome. I'd especially like feedback from people who maintain embedded/hardware, OS/kernel, robotics, or scientific software, since those groups were small in the sample.

## License

[MIT](LICENSE). Use the templates however you want; attribution isn't required.
