<!--
  Infrastructure / DevOps / developer-tools README template.
  Be explicit about prerequisites, what the tool changes or deploys, and how to try it safely.
  Include a rollback or cleanup note if it touches production resources.
-->

# [tool name]

[One or two sentences on the operational problem this solves and where it runs: local machine,
CI, Kubernetes, cloud account, etc.]

[![Release](https://img.shields.io/badge/release-v0.0.0-blue?style=flat-square)](#)
[![CI](https://img.shields.io/badge/build-passing-brightgreen?style=flat-square)](#)
[![License](https://img.shields.io/badge/license-[LICENSE]-blue?style=flat-square)](LICENSE)

## Requirements

- [Cloud account / cluster / tool] with [minimum version]
- [Credentials or permissions needed]
- [Runtime / OS requirement]

## Install

```bash
[package-manager / binary / Helm / plugin install command]
```

## Quick start

[Describe the smallest safe example — use a local cluster, sandbox, or dry run where possible.]

```bash
[init or configure command]
[tool] [plan/dry-run command]
[tool] [apply/run command]
```

Expected result: [what gets created or changed, and how to confirm it worked].

## What it manages

- [Resource or workflow] — [what the tool does and any caveat]
- [Resource or workflow] — [what the tool does and any caveat]
- [Resource or workflow] — [what the tool does and any caveat]

## Configuration

| Option | Default | Notes |
|---|---|---|
| `[flag or env]` | `[default]` | [when to change it] |
| `[flag or env]` | `[default]` | [when to change it] |

Precedence and the full reference are in [configuration]([config-docs-url]).

## Production notes

[Permissions/IAM, state/backups, HA, resource limits, upgrade path, and cleanup/teardown
commands. Keep it short and link to runbooks for details.]

## Security

[What credentials the tool reads, what it writes, and how to report a vulnerability.]
See [SECURITY.md](SECURITY.md).

## Troubleshooting

- **[Symptom]:** [likely cause and fix].
- **[Symptom]:** [likely cause and fix].

## Documentation

- [Getting started]([docs-url])
- [Configuration reference]([config-docs-url])
- [Operations / runbooks]([operations-url])
- [Examples]([examples-url])

## License

[License Name](LICENSE)
