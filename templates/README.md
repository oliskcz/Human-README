<!--
  README template chooser.
  Pick the closest version, replace the bracketed placeholders, and delete anything that does
  not help a reader understand, install, or use the project.
-->

# README templates

These templates come from the README research in this workspace: 5,000 top-starred GitHub
repositories were discovered, 4,997 READMEs were collected and parsed, and 3,871 qualifying
technical repositories were ranked and analyzed. The wording here is deliberately plain and
direct so it reads like something a maintainer wrote, not like a brochure.

## 1. Pick a size

| Version | Use it when | File |
|---|---|---|
| **Minimal** | Small library, CLI, single-purpose tool, or a project with a complete docs site. Around 100–250 words. | [`versions/minimal.md`](versions/minimal.md) |
| **Standard** | The default for most libraries, frameworks, tools, and apps. Roughly 500–1,200 words. | [`versions/standard.md`](versions/standard.md) |
| **Full** | Platforms, self-hosted services, complex frameworks, desktop apps, or systems with real configuration and architecture. | [`versions/full.md`](versions/full.md) |

The root-level [`../README_TEMPLATE.md`](../README_TEMPLATE.md) is based on the standard version.

## 2. Or start from your project type

| Project type | File | What changes most |
|---|---|---|
| Library / SDK | [`project-types/library-sdk.md`](project-types/library-sdk.md) | Install command, minimal import, compatibility table, API docs link |
| Framework | [`project-types/framework.md`](project-types/framework.md) | Mental model, create/run path, core concepts, guides hub |
| CLI tool | [`project-types/cli.md`](project-types/cli.md) | Install matrix, real command with output, common commands |
| Application / desktop app | [`project-types/application.md`](project-types/application.md) | Screenshot, downloads per platform, first-run path, privacy/data notes |
| Backend service / API | [`project-types/backend-api.md`](project-types/backend-api.md) | Run locally, one API call, config table, auth, deployment |
| Infrastructure / DevOps | [`project-types/infra-devtools.md`](project-types/infra-devtools.md) | Requirements, safe dry run, what it changes, production/security notes |
| AI / ML | [`project-types/ai-ml.md`](project-types/ai-ml.md) | Hardware requirements, install, inference example, models/data, evaluation, limits, citation |
| Embedded / hardware | [`project-types/embedded-hardware.md`](project-types/embedded-hardware.md) | Supported boards table, toolchain, build/flash, wiring, safety |
| OS / kernel | [`project-types/os-kernel.md`](project-types/os-kernel.md) | Supported targets, build path, boot/run, source layout, docs hub |

## 3. Keep it human

Read [`HUMAN_VOICE_GUIDE.md`](HUMAN_VOICE_GUIDE.md) before you publish. The short version:

- Replace `[bracketed placeholders]` with real facts or delete the line.
- Show one working command and one real example before listing features.
- Cut hype words, decorative emoji, sponsor blocks, and release-news logs from the top of the page.
- Let sections be as long as they need to be. Not every list needs three bullets.
- If a section is mostly a link to your docs, just link to your docs.
