# Arduino_package

This directory contains the complete Arduino IDE board package for Realtek AmebaD, including the SDK source, build/upload tools, and versioned release archives.

## Structure

```
Arduino_package/
├── hardware/                              # The Arduino hardware package (see hardware/README.md)
│   ├── boards.txt                         #   Board definitions for Arduino IDE
│   ├── platform.txt                       #   Compiler, linker, and upload tool configuration
│   ├── cores/ambd/                        #   Arduino core implementation (setup/loop, GPIO, Serial, WiFi, etc.)
│   ├── libraries/                         #   26 built-in Arduino libraries
│   ├── variants/                          #   Per-board pin mappings + precompiled libraries
│   └── system/                            #   Realtek SDK (FreeRTOS, LwIP, mbedTLS, HAL drivers)
│
├── ameba_d_tools_windows/                 # Windows build & upload tools
├── ameba_d_tools_linux/                   # Linux build & upload tools
├── ameba_d_tools_macos/                   # macOS build & upload tools
│   Each contains:
│   ├── postbuild_img2_arduino_*           #   Post-build tool: converts ELF to flashable binary
│   ├── upload_image_tool_*                #   UART flash upload tool
│   ├── amebasize*                         #   Binary size reporting tool
│   ├── DownloadServer*                    #   OTA download server
│   ├── bsp/image/                         #   Boot images + PMU wake-pin binaries
│   ├── debug/                             #   J-Link debug scripts
│   └── tools/{platform}/src/             #   C/C++ source code for all tools above
│
├── release/                               # Versioned release archives (.tar.gz / .tar.bz2)
│   ├── ameba_d-{ver}-build{date}.tar.gz  #   Hardware package releases (v1.0.0 through v3.2.0)
│   ├── ameba_d_toolchain_{os}-*.tar.bz2  #   ARM GCC toolchain packages
│   └── ameba_d_tools_{os}-*.tar.gz       #   Host tools packages per version
│
├── package_realtek_amebad_early_index.json      # Arduino Boards Manager index (dev/early)
└── package_realtek.com_amebad_early_index.json  # Arduino Boards Manager index (alternate URL)
```

## How It Works

1. Users add a **Boards Manager URL** (pointing to the JSON index) in Arduino IDE Preferences.
2. Arduino IDE downloads the hardware package and toolchain from `release/`.
3. `hardware/platform.txt` tells Arduino IDE how to compile, link, and upload.
4. The **post-build tool** converts the compiled ELF into `km0_km4_image2.bin` (the flashable firmware).
5. The **upload tool** writes the firmware over UART serial to the board's flash memory.

## Tools Directory Layout

All three platform tools directories (`ameba_d_tools_windows/`, `_linux/`, `_macos/`) are structurally identical. Each contains:

| File | Purpose |
|------|---------|
| `postbuild_img2_arduino_*` | Converts `application.axf` (ELF) into `km0_km4_image2.bin` by combining boot + application images |
| `upload_image_tool_*` | Flashes firmware to the board over UART serial (up to 1.5 Mbaud) |
| `amebasize*` | Reports code/data/BSS memory usage from the compiled binary |
| `DownloadServer*` | Serves firmware images for OTA (over-the-air) updates |
| `bsp/image/PMU_bins/` | Pre-built Power Management Unit binaries for different wake-pin configurations |
| `tools/{os}/pad`, `pick` | Binary manipulation utilities used during post-build |
| `tools/{os}/src/` | Full C/C++ source code for all the above tools |
