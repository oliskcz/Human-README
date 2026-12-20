<!--
  Embedded / hardware README template.
  Start with the exact hardware that works and the toolchain needed to build it. People need to
  know whether their board is supported before they read feature details.
-->

# [project / firmware name]

[What the firmware or hardware project does and what it runs on. One or two sentences.]

[![License](https://img.shields.io/badge/license-[LICENSE]-blue?style=flat-square)](LICENSE)
[![Hardware](https://img.shields.io/badge/hardware-[board]-orange?style=flat-square)](#supported-hardware)

## Supported hardware

| Board / revision | MCU / SoC | Flash | Status | Notes |
|---|---|---|---|---|
| [board] | [chip] | [size] | [stable / experimental] | [pinout or revision caveat] |

<!-- Optional photo or wiring diagram with a caption. -->

## Requirements

- [Toolchain: compiler, SDK, IDE, Python, etc., with versions]
- [Debug probe / cable / driver]
- [Board jumpers, power supply, or external components]

## Build

```bash
[install toolchain or dependencies]
[build command]
```

Firmware output: `[path/to/firmware.bin]`.

## Flash and verify

```bash
[flash command]
```

[Explain how to confirm the board is running: LED pattern, serial output, test command, etc.]

```text
[expected serial output]
```

## Wiring / pinout

[Table or short description of pins, buses, and power requirements. Include a diagram in
docs/assets if wiring is non-obvious.]

| Function | Pin | Notes |
|---|---|---|
| [signal] | [pin] | [voltage / pull-up / direction] |

## Configuration

[Build flags, config file, or runtime options users commonly change.]

## Troubleshooting and safety

- **[Symptom]:** [likely cause and fix].
- [Voltage, power, flashing, or recovery cautions.]

## Documentation

- [Hardware notes]([hardware-docs-url])
- [Protocol / API reference]([api-docs-url])
- [Examples]([examples-url])

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for test rigs, coding style, and how to run hardware-in-
the-loop or host-side tests.

## License

[License Name](LICENSE). Include third-party or vendor SDK terms if they differ.
