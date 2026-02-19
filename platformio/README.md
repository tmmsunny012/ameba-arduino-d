# PlatformIO Support for AmebaD

PlatformIO platform package enabling CLI-based builds and uploads for Realtek AmebaD boards
using the Arduino framework. This replaces the Arduino IDE workflow with PlatformIO's
SCons-based build system and adds a cross-platform Python UART flasher.

For full technical documentation, see [porting.md](porting.md).

## Quick Start

1. Create a `platformio.ini` in your project:

```ini
[env:bw16]
platform = amebad
board = rtl8720dn_bw16
framework = arduino
monitor_speed = 115200
```

2. Build and upload:

```bash
pio run -e bw16              # compile
pio run -e bw16 -t upload    # flash to board
pio device monitor           # open serial monitor
```

## Supported Boards

| Board ID | Board Name | SoC | Upload Speed |
|----------|-----------|-----|--------------|
| `rtl8722dm` | AMB21/AMB22 (RTL8722DM/CSM) | RTL8722DM | 1,500,000 |
| `rtl8722dm_mini` | AMB23 (RTL8722DM Mini) | RTL8722DM | 1,500,000 |
| `rtl8720dn_bw16` | Ai-Thinker BW16 (RTL8720DN) | RTL8720DN | 1,500,000 |
| `sparkfun_awcu488` | SparkFun AzureWave Thing Plus | RTL8721DM | 1,500,000 |
| `amb25` | AMB25 (RTL8720DF) | RTL8720DF | 1,500,000 |
| `amb26` | AMB26 (RTL8720DF) | RTL8720DF | 1,500,000 |
| `ublox_noraw30` | u-blox NORA-W30 (RTL8720DF) | RTL8720DF | 921,600 |
| `sparkfun_noraw306` | SparkFun NORA-W306 (RTL8720DF) | RTL8720DF | 921,600 |

## Directory Structure

```
platformio/
├── porting.md                  # Full technical documentation (735 lines)
├── platform-amebad/            # PlatformIO platform package
│   ├── platform.json           #   Platform manifest (name, toolchain, framework)
│   ├── platform.py             #   Platform Python class (package config, debug tools)
│   ├── boards/                 #   8 board JSON definitions
│   └── builder/
│       ├── main.py             #   SCons build entry point (toolchain, post-build, upload)
│       ├── upload_amebad.py    #   Cross-platform Python UART flasher (replaces C++ tools)
│       └── frameworks/
│           └── arduino.py      #   Arduino framework SCons config (flags, includes, libs)
└── project-example/            # Working example project
    ├── platformio.ini          #   8 board environments configured
    └── src/main.cpp            #   Blink sketch
```

## Key Features

- **Pure-Python flasher** (`upload_amebad.py`) — replaces platform-specific C++ upload binaries, works everywhere pyserial is available
- **Auto-reset support** — DTR/RTS-based automatic bootloader entry for BW16 (and boards with auto-reset circuit)
- **Same SDK** — uses the identical Arduino core, libraries, and precompiled Realtek SDK from `Arduino_package/hardware/`
- **J-Link debug** — board definitions include SEGGER J-Link GDB server configuration

## Build Pipeline

```
Source (.ino/.cpp)
    → arm-none-eabi-g++ (ARMv8-M + DSP + hard-float)
    → Link with 20+ precompiled .a libraries
    → postbuild_img2_arduino_* produces km0_km4_image2.bin
    → upload_amebad.py flashes over UART serial
```
