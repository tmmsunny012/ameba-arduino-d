# Ameba Arduino SDK (AmebaD)

Arduino-compatible SDK for Realtek's **AmebaD** family of Wi-Fi + Bluetooth LE microcontrollers.
Based on dual-core ARM Cortex-M33 (200 MHz) + Cortex-M23, with 802.11 a/b/g/n Wi-Fi and BLE 5.0.

## Supported Boards

| Board | SoC | Wi-Fi | Notes |
|-------|-----|-------|-------|
| AMB21 / AMB22 | RTL8722DM / RTL8722CSM | 2.4 + 5 GHz | Full-featured dev board, 29 GPIO |
| AMB23 | RTL8722DM Mini | 2.4 + 5 GHz | Compact form factor |
| BW16 / BW16-TypeC | RTL8720DN | 2.4 GHz | Ai-Thinker module, 13 GPIO |
| SparkFun AW-CU488 | RTL8721DM | 2.4 + 5 GHz | SparkFun Thing Plus form factor |
| AMB25 | RTL8720DF | 2.4 GHz | 4MB flash |
| AMB26 | RTL8720DF | 2.4 GHz | 4MB flash |
| u-blox NORA-W30 | RTL8720DF | 2.4 GHz | u-blox module |
| SparkFun NORA-W306 | RTL8720DF | 2.4 GHz | SparkFun Thing Plus |
| Datalogger Kevin's Lab | RTL8720DF | 2.4 GHz | Arduino IDE only |

## Branches

| Branch | Usage | Boards Manager URL |
|--------|-------|--------------------|
| `master` | Stable release | https://github.com/Ameba-AIoT/ameba-arduino-d/raw/master/Arduino_package/package_realtek_amebad_index.json |
| `dev` | Pull requests & early release | https://github.com/Ameba-AIoT/ameba-arduino-d/raw/dev/Arduino_package/package_realtek_amebad_early_index.json |

For all release information, visit the [Releases page](https://github.com/Ameba-AIoT/ameba-arduino-d/releases).

## Getting Started with Arduino IDE

> Full guide: http://www.amebaiot.com/ameba-arduino-getting-started/

1. **Add Boards Manager URL** - In Arduino IDE go to **File > Preferences > Additional Boards Manager URLs** and add:
   ```
   https://github.com/Ameba-AIoT/ameba-arduino-d/raw/master/Arduino_package/package_realtek_amebad_index.json
   ```

2. **Install the board** - Open **Tools > Board > Board Manager**, search for `ameba`, and install **Realtek Ameba**.

3. **Select your board** - Go to **Tools > Board > AmebaD ARM (32-bits) Boards** and select your model.

## Getting Started with PlatformIO

See [platformio/README.md](platformio/README.md) for setup instructions, or [platformio/porting.md](platformio/porting.md) for full technical documentation.

Quick start:
```ini
; platformio.ini
[env:bw16]
platform = amebad
board = rtl8720dn_bw16
framework = arduino
monitor_speed = 115200
```

## Repository Structure

```
ameba-arduino-d/
├── Arduino_package/          # Arduino IDE board package (SDK, tools, releases)
│   ├── hardware/             #   Arduino core, 26 libraries, board variants, Realtek SDK
│   ├── ameba_d_tools_*/      #   Platform-specific build & upload tools
│   └── release/              #   Versioned release archives
├── Arduino_zip_libraries/    # Optional add-on libraries (crypto, display, camera, ML, etc.)
├── Ameba_misc/               # Supplementary tools, Fritzing parts, firmware images, patches
├── platformio/               # PlatformIO platform support
│   ├── platform-amebad/      #   Platform package (boards, build scripts, flasher)
│   └── project-example/      #   Working example project
├── .github/                  # CI workflows, issue/PR templates
├── CONTRIBUTING.md           # Contribution guidelines
└── CODE_OF_CONDUCT.md        # Contributor Covenant v2.0
```

Each directory contains its own `README.md` with detailed descriptions.

## Contributing

Please read the [Contribution Guidelines](CONTRIBUTING.md) and [Coding Style](https://github.com/Ameba-AIoT/ameba-arduino-d/wiki/Contributing-to-Ameba) before submitting a pull request.

## License

See [LICENSE](LICENSE) for details.
