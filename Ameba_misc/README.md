# Ameba_misc

Supplementary materials, tools, hardware resources, and patches for the AmebaD Arduino SDK.
These are **not** part of the core SDK — they provide additional tooling, reference designs, and helper utilities.

## Contents

| Directory | Description |
|-----------|-------------|
| `Autoflash_patch/` | Auto-flash upload tool that uses DTR/RTS to reset the board into bootloader mode, eliminating manual button presses. Supports CP2102, CH340, and FT232RL USB-serial chips. Includes C++ source and pre-built binaries for Windows/Linux/macOS. **Has its own [README.md](Autoflash_patch/README.md).** |
| `ESP_ATCMD_on_AmebaD/` | Firmware that turns an AmebaD into a Wi-Fi modem speaking the ESP-AT command set. Use an Arduino board to send AT commands over UART to the AmebaD for Wi-Fi/TCP/SSL connectivity. Includes MQTT example and PDF guide. **Has its own [readme.md](ESP_ATCMD_on_AmebaD/readme.md).** |
| `Example_Samples/` | Data files used by Arduino examples: a 48kHz/16-bit stereo WAV audio sample and a minimal HTML test page for the web server example. |
| `Example_Tools/UDP_Calculate/` | PC-side companion tools (C++ source + pre-built binaries) for measuring UDP network latency with an AmebaD board. Three tools: SendDelay, ReceiveDelay, ReceiveTimeout. |
| `Fritzing and Pinmux/` | Fritzing part files (`.fzpz`) and graphics (PNG/SVG) for all supported boards: EVB photos, PCB layouts, schematic diagrams, and pin mapping charts. Covers AMB21/22, AMB23, AMB25, AMB26, BW16, BW16-TypeC, SparkFun AW-CU488, plus older AMB01/AMB02. |
| `Image_Releated/` | Pre-built firmware binary images (KM0/KM4 bootloaders, KM0 application, flash loader agent), the Realtek MP (Mass Production) Image Tool for batch flashing, and its PDF application note. |
| `Offline_SDK_installation_tool/` | OS-specific scripts (Windows `.cmd`, Linux/macOS `.sh`) to pre-populate the Arduino15 staging cache for offline SDK installation without internet access. |
| `TensorFlowLite_patch/` | Three patched SDK header files that fix compile-time incompatibilities with TensorFlow Lite for Microcontrollers: restores standard `printf`, suppresses GCC warnings in CMSIS, and removes conflicting ctype macro redefinitions. |
| `Ameba_Icon/` | Compiled icon object file (`ico-out.o`) embedded into Windows `.exe` tools for application icon. |

## Flash Memory Map (from Image_Releated)

| Image | Flash Address |
|-------|---------------|
| `km0_boot_all.bin` | `0x08000000` |
| `km4_boot_all.bin` | `0x08004000` |
| `km0_km4_image2.bin` | `0x08006000` |

## Board Graphics Available (Fritzing and Pinmux)

Pin mapping diagrams and Fritzing parts are available for:
- AMB21 / AMB22 (RTL8722DM / RTL8722CSM)
- AMB23 (RTL8722DM Mini)
- AMB25 / AMB26 (RTL8720DF)
- BW16 / BW16-TypeC (RTL8720DN)
- SparkFun AzureWave Thing Plus AW-CU488 (RTL8721DM)
- AMB01 (RTL8195AM) / AMB02 (RTL8710AF) — older generation
