<!--
  Operating system / kernel README template.
  Kernel and OS READMEs are usually short pointers to serious documentation. Give readers the
  supported targets, the build path, and where the real docs live. Do not paste a handbook here.
-->

# [OS / kernel name]

[What the system is, which targets it supports, and the project's current status or scope.]

[![License](https://img.shields.io/badge/license-[LICENSE]-blue?style=flat-square)](LICENSE)

## Supported targets

- [Architecture / board / platform]
- [Architecture / board / platform]

## Build requirements

- [Compiler/toolchain versions]
- [Build tools: make, cmake, meson, cross-compilers, etc.]
- [Host packages or disk space]

## Build

```bash
[fetch dependencies / configure]
[build command]
```

Output artifacts and image layout are described in [build documentation]([build-docs-url]).

## Run

[Explain how to boot the result: VM, emulator, hardware flashing, or container. Give the
shortest tested command.]

```bash
[run / boot command]
```

## Configuration

[Point to defconfig/Kconfig/menuconfig or equivalent; mention a few high-level options only.]

## Source layout

| Path | What lives there |
|---|---|
| `[dir/]` | [subsystem or tool] |
| `[dir/]` | [subsystem or tool] |

## Documentation

- [Architecture overview]([architecture-url])
- [Build and boot guide]([build-docs-url])
- [Subsystem / API docs]([docs-url])
- [Issue tracker / mailing list / forum]([community-url])

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for coding style, sign-off rules, and test expectations.

## Security

Report vulnerabilities privately through [SECURITY.md](SECURITY.md).

## License

[License Name](LICENSE)
