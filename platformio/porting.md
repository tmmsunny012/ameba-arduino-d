# Porting the AmebaD Arduino SDK to PlatformIO

This document explains how the Realtek AmebaD Arduino SDK was ported from the
Arduino IDE to PlatformIO as a custom platform. It covers the project structure,
the mapping from Arduino's `platform.txt`/`boards.txt` to PlatformIO's
configuration system, and the key technical decisions made along the way.

---

## Table of Contents

1. [Overview](#overview)
2. [Repository Layout](#repository-layout)
3. [Platform Definition](#platform-definition)
4. [Board Definitions](#board-definitions)
5. [Builder Scripts](#builder-scripts)
   - [main.py -- Platform Entry Point](#mainpy----platform-entry-point)
   - [frameworks/arduino.py -- Arduino Framework](#frameworksarduinopy----arduino-framework)
   - [upload_amebad.py -- Cross-Platform UART Flasher](#upload_amebadpy----cross-platform-uart-flasher)
6. [Build Pipeline](#build-pipeline)
7. [Flash Protocol](#flash-protocol)
8. [Post-Build Image Generation](#post-build-image-generation)
9. [Project Example](#project-example)
10. [Mapping from Arduino IDE to PlatformIO](#mapping-from-arduino-ide-to-platformio)
11. [Cross-Platform Considerations](#cross-platform-considerations)
12. [Key Technical Decisions](#key-technical-decisions)
13. [Known Issues and Workarounds](#known-issues-and-workarounds)
14. [Adding a New Board](#adding-a-new-board)

---

## Overview

The Realtek AmebaD family (RTL8722DM, RTL8720DN, RTL8720DF) is a Wi-Fi and
Bluetooth LE combo SoC based on an ARM Cortex-M33 core running at 200 MHz.
Realtek provides an Arduino SDK that works with the Arduino IDE. This project
ports that SDK to PlatformIO, enabling:

- CLI-based build and upload (`pio run`, `pio run -t upload`)
- IDE integration (VS Code, CLion, etc.)
- Library dependency management
- Multi-environment builds (compile for multiple boards in one project)
- Cross-platform upload (Windows, macOS, Linux) via a Python flasher

The platform is called `amebad` and supports 8 boards out of the box.

---

## Repository Layout

```
ameba-arduino-d/                        # Root repository (= framework package)
|
+-- Arduino_package/
|   +-- hardware/                       # Arduino SDK
|   |   +-- boards.txt                  # Arduino IDE board definitions
|   |   +-- platform.txt               # Arduino IDE compiler/linker config
|   |   +-- cores/ambd/                # Arduino core (main.cpp, Serial, etc.)
|   |   +-- variants/                  # Per-board pin maps & linker scripts
|   |   |   +-- rtl8720dn_bw16/
|   |   |   +-- rtl8722dm/
|   |   |   +-- common_libs/           # Precompiled .a libraries + linker scripts
|   |   +-- libraries/                 # Built-in Arduino libraries (WiFi, BLE, etc.)
|   |   +-- system/                    # Realtek HAL, RTOS, drivers, firmware
|   |
|   +-- ameba_d_tools_windows/         # Windows-specific tools
|   |   +-- postbuild_img2_arduino_windows.exe
|   |   +-- imgtool_flashloader_amebad.bin
|   |   +-- km0_boot_all.bin
|   |   +-- km4_boot_all.bin
|   |   +-- bsp/image/                 # Board support images
|   |   +-- tools/windows/             # pick.exe, pad.exe, etc.
|   |
|   +-- ameba_d_tools_macos/           # macOS-specific tools
|   +-- ameba_d_tools_linux/           # Linux-specific tools
|
+-- platformio/
    +-- porting.md                      # <-- This document
    |
    +-- platform-amebad/                # PlatformIO platform package
    |   +-- platform.json               # Platform manifest
    |   +-- platform.py                 # Platform class (Python)
    |   +-- boards/                     # Board JSON definitions (8 boards)
    |   |   +-- rtl8720dn_bw16.json
    |   |   +-- rtl8722dm.json
    |   |   +-- rtl8722dm_mini.json
    |   |   +-- sparkfun_awcu488.json
    |   |   +-- amb25.json
    |   |   +-- amb26.json
    |   |   +-- ublox_noraw30.json
    |   |   +-- sparkfun_noraw306.json
    |   +-- builder/
    |       +-- main.py                 # SCons build entry point
    |       +-- upload_amebad.py        # Python UART flash uploader
    |       +-- frameworks/
    |           +-- arduino.py          # Arduino framework config
    |
    +-- project-example/                # Example PlatformIO project
        +-- platformio.ini
        +-- src/main.cpp
```

---

## Platform Definition

### platform.json

The platform manifest registers `amebad` with PlatformIO. Key sections:

```json
{
  "name": "amebad",
  "title": "Realtek AmebaD",
  "version": "1.0.0",
  "engines": { "platformio": "^5.0.0" },
  "frameworks": {
    "arduino": {
      "package": "framework-arduinoamebad",
      "script": "builder/frameworks/arduino.py"
    }
  },
  "packages": {
    "toolchain-gccarmnoneeabi": {
      "type": "toolchain",
      "version": "~1.100301.0"
    },
    "framework-arduinoamebad": {
      "type": "framework",
      "optional": true
    }
  }
}
```

- **Toolchain**: Uses PlatformIO's pre-built ARM GCC 10.3.1 (`toolchain-gccarmnoneeabi`).
  Version `~1.100301.0` maps to GCC 10.3.1. Alternate versions 9.x and 12.x are
  listed under `optionalVersions` for compatibility testing.
- **Framework**: The Arduino SDK is packaged as `framework-arduinoamebad`. It is
  marked `optional` here and made required at runtime by `platform.py` when
  `framework = arduino` is set.
- **No separate upload tool package**: The flash tools (postbuild, flashloader
  binaries) live inside the framework package under `Arduino_package/ameba_d_tools_*/`.
  The Python uploader (`upload_amebad.py`) lives in the platform's `builder/` directory.

### platform.py

The platform class `AmebadPlatform` extends `PlatformBase` with three responsibilities:

1. **`configure_default_packages()`**: Makes the Arduino framework package
   non-optional when `framework = arduino` is specified.
2. **`get_boards()` / `_add_default_debug_tools()`**: Injects J-Link debug
   server configuration into every board definition.
3. **`get_os_type()`**: Detects the host OS for selecting platform-specific tools.

---

## Board Definitions

Each board is a JSON file in `boards/`. Example (`rtl8720dn_bw16.json`):

```json
{
  "build": {
    "core": "ambd",
    "cpu": "cortex-m33",
    "extra_flags": "-mthumb -DCORE_RTL8720DN -DBOARD_AITHINKER_BW16 -DArduino_STD_PRINTF",
    "f_cpu": "200000000L",
    "mcu": "rtl8720dn",
    "variant": "rtl8720dn_bw16",
    "ldscript": "amebad_img2_is_arduino_std.ld"
  },
  "debug": {
    "jlink_device": "Cortex-M33",
    "default_tool": "jlink",
    "onboard_tools": ["jlink"]
  },
  "frameworks": ["arduino"],
  "name": "Ai-Thinker BW16 (RTL8720DN)",
  "upload": {
    "maximum_ram_size": 524288,
    "maximum_size": 2097152,
    "protocol": "serial",
    "speed": 1500000,
    "auto_mode": "Enable",
    "require_upload_port": true
  }
}
```

**Mapping from `boards.txt`**:

| boards.txt field               | JSON field                     |
|--------------------------------|--------------------------------|
| `build.core`                   | `build.core`                   |
| `build.variant`                | `build.variant`                |
| `build.ldscript`               | `build.ldscript`               |
| `build.extra_flags`            | `build.extra_flags`            |
| `upload.maximum_size`          | `upload.maximum_size`          |
| `upload.speed`                 | `upload.speed`                 |

Custom fields `upload.auto_mode` and `upload.erase_flash` are AmebaD-specific
and read by the upload script.

### Supported Boards

| Board ID            | Name                                | MCU        | Upload Speed |
|---------------------|-------------------------------------|------------|--------------|
| `rtl8722dm`         | AMB21/AMB22 (RTL8722DM)             | RTL8722DM  | 1,500,000    |
| `rtl8722dm_mini`    | AMB23 (RTL8722DM Mini)              | RTL8722DM  | 1,500,000    |
| `rtl8720dn_bw16`    | Ai-Thinker BW16 (RTL8720DN)         | RTL8720DN  | 1,500,000    |
| `sparkfun_awcu488`  | SparkFun AzureWave Thing Plus       | RTL8721DM  | 1,500,000    |
| `amb25`             | AMB25 (RTL8720DF)                   | RTL8720DF  | 1,500,000    |
| `amb26`             | AMB26 (RTL8720DF)                   | RTL8720DF  | 1,500,000    |
| `ublox_noraw30`     | u-blox NORA-W30 (RTL8720DF)         | RTL8720DF  | 921,600      |
| `sparkfun_noraw306` | SparkFun Thing Plus NORA-W306       | RTL8720DF  | 921,600      |

All boards share: Cortex-M33 @ 200 MHz, 512 KB RAM, 2 MB Flash, serial upload.

---

## Builder Scripts

PlatformIO uses [SCons](https://scons.org/) as its build engine. Builder scripts
are Python files loaded into the SCons environment via `exec()`.

### main.py -- Platform Entry Point

**Role**: Loaded by PlatformIO as `$BUILD_SCRIPT`. Configures the toolchain,
post-build hooks, and upload command, then calls `env.BuildProgram()`.

**Key operations**:

1. **Toolchain setup**: Sets `CC`, `CXX`, `AR`, `OBJCOPY`, etc. to
   `arm-none-eabi-*` from the PlatformIO toolchain package.

2. **Output naming**: `PROGNAME="application"`, `PROGSUFFIX=".axf"` -- the
   postbuild tool expects the input file to be named `application.axf`.

3. **Tools directory resolution**: Finds `ameba_d_tools_{windows,macos,linux}`
   inside the framework package. Uses two layout detection strategies:
   - Full repo: `Arduino_package/` subdirectory present
   - Hardware-only: framework root is the SDK root

4. **Post-build hook** (`postbuild_image()`): After linking, invokes the
   platform-specific `postbuild_img2_arduino_*.exe` binary to generate
   `km0_km4_image2.bin`. Uses `subprocess.run(cwd=TOOLS_DIR)` so the tool
   can find its helper binaries (pick, pad, cygwin1.dll on Windows).

5. **Upload command**: Invokes `upload_amebad.py` via `$PYTHONEXE` (PlatformIO's
   bundled Python). Passes the tools directory, serial port, baud rate, and
   auto-mode flag.

**Important**: SCons scripts loaded via `exec()` do not have `__file__` defined.
Use `platform.get_dir()` to get the platform installation directory.

### frameworks/arduino.py -- Arduino Framework

**Role**: Loaded by `BuildFrameworks()` when `framework = arduino`. Configures
the entire SDK: compiler flags, include paths, libraries, and builds the
Arduino core.

**Structure**:

```
1. SDK directory resolution (auto-detect layout)
2. Architecture flags (Cortex-M33, hard float, DSP)
3. Preprocessor defines (ARDUINO_SDK, CONFIG_PLATFORM_8721D, etc.)
4. SDK include paths (80+ directories)
5. Precompiled library list (20 .a files)
6. Linker wrap symbols (22 string/memory functions)
7. Multilib library path resolution
8. Apply all settings to SCons environment
9. Build Arduino core + variant as static libraries
```

**Mapping from `platform.txt`**:

| platform.txt key              | arduino.py equivalent         |
|-------------------------------|-------------------------------|
| `compiler.c.flags`            | `CCFLAGS` + `CFLAGS`          |
| `compiler.cpp.flags`          | `CCFLAGS` + `CXXFLAGS`        |
| `compiler.c.elf.flags`        | `LINKFLAGS`                   |
| `compiler.c.elf.extra_flags`  | `LINKFLAGS` (wrap symbols)    |
| `compiler.ameba.c.include`    | `CPPPATH`                     |
| `compiler.ameba.c.flags`      | `CPPDEFINES`                  |
| `compiler.ameba.ar.list`      | `LIBS` + `LIBPATH`            |
| `compiler.c.elf.cmd`          | `CC` (set in main.py)         |

**Architecture flags** (Cortex-M33, ARMv8-M Mainline):
```
-march=armv8-m.main+dsp -mthumb -mcmse
-mfloat-abi=hard -mfpu=fpv5-sp-d16
-mcpu=cortex-m33
```

**Multilib resolution**: The toolchain ships with multiple library variants.
For hard-float v8-m.main, the correct path is:
```
arm-none-eabi/lib/thumb/v8-m.main+fp/hard/
lib/gcc/arm-none-eabi/<version>/thumb/v8-m.main+fp/hard/
```

**Library naming quirk**: Most precompiled libraries follow the `lib<name>.a`
convention (e.g., `liblib_wlan.a` for `-llib_wlan`). However, `btgap.a` does
not have a `lib` prefix, so it is linked with `-l:btgap.a` (colon syntax for
exact filename matching).

### upload_amebad.py -- Cross-Platform UART Flasher

**Role**: Replaces the platform-specific C++ `upload_image_tool_*.exe` binaries
with a single Python script using `pyserial`. Works on Windows, macOS, and Linux.

**Dependencies**: Only `pyserial`, which is bundled with PlatformIO.

**Usage**:
```
python upload_amebad.py <tools_dir> <serial_port> [--baudrate=N] [--auto] [--verbose=N]
```

**Protocol implementation** (see [Flash Protocol](#flash-protocol) for details):
- DTR/RTS auto-reset to enter UART download mode
- Baud rate negotiation (up to 1.5 Mbaud)
- Flashloader upload to RAM
- SPI flash erase, write, and checksum verification
- Hard reset to boot the new firmware

---

## Build Pipeline

```
  platformio.ini
       |
       v
  +------------------+
  | platform.json    |  Package resolution (toolchain, framework)
  | platform.py      |
  +------------------+
       |
       v
  +------------------+
  | builder/main.py  |  Toolchain config, post-build hook, upload cmd
  +------------------+
       |
       | env.BuildProgram()
       |   -> BuildFrameworks()
       v
  +-------------------------------+
  | builder/frameworks/arduino.py |  SDK includes, flags, libraries
  +-------------------------------+
       |
       | env.BuildLibrary("FrameworkArduino", cores/ambd/)
       | env.BuildLibrary("FrameworkArduinoVariant", variants/<board>/)
       v
  +-------------------+
  | Compile & Link    |  arm-none-eabi-gcc -> application.axf
  +-------------------+
       |
       | AddPostAction -> postbuild_image()
       v
  +-------------------+
  | postbuild tool    |  nm, objcopy, pick, pad -> km0_km4_image2.bin
  +-------------------+
       |
       | pio run -t upload
       v
  +-------------------+
  | upload_amebad.py  |  UART flash via pyserial
  +-------------------+
       |
       v
     Device
```

---

## Flash Protocol

The AmebaD UART flash protocol is a binary protocol over serial. The Python
flasher (`upload_amebad.py`) implements it based on the C++ reference at
`Ameba_misc/Autoflash_patch/src/upload_image_tool.cpp`.

### Flash Memory Map

| File                          | Flash Address | Description           |
|-------------------------------|---------------|-----------------------|
| `imgtool_flashloader_amebad.bin` | `0x082000` (RAM) | Bootloader helper  |
| `km0_boot_all.bin`            | `0x8000000`   | KM0 boot image        |
| `km4_boot_all.bin`            | `0x8004000`   | KM4 boot image        |
| `km0_km4_image2.bin`          | `0x8006000`   | Application image     |

### Protocol Constants

- `SYNC = 0x15` -- Device sends this when ready for a command
- `ACK = 0x06` -- Device sends this after successfully processing a command

### Protocol Flow

```
1.  Auto-reset         DTR/RTS toggle -> device enters download mode
2.  Sync               Wait for 2x SYNC at 115200 baud
3.  Speed negotiation   cmd 0x05 <sub_cmd> -> switch baud -> cmd 0x07 -> sync
4.  Upload flashloader  write_block() to RAM at 0x082000
5.  Execute flashloader cmd 0x04
6.  Re-init             Switch back to 115200, wait 2x SYNC
7.  SPI flash init      cmd 0x26 0x01 0x01 0x00
8.  Erase flash          cmd 0x17 <addr> <num_sectors> for each region
9.  Speed negotiation   Switch to high baud for bulk transfer
10. Write images        write_block() for km0_boot, km4_boot, km0_km4_image2
11. Execute             cmd 0x04
12. Re-init             Switch to 115200
13. Verify checksums    cmd 0x27 <addr> <size> -> compare u32 checksums
14. Hard reset          DTR/RTS toggle -> device boots normally
```

### Write Block Protocol (1KB chunks)

Each 1032-byte packet:
```
Byte 0:        0x02 (write command)
Byte 1:        seq_id (incrementing, wraps at 0xFF)
Byte 2:        ~seq_id
Bytes 3-6:     address (uint32 little-endian)
Bytes 7-1030:  1024 bytes of data
Byte 1031:     checksum (0xFF + sum of bytes 0..1030, truncated to u8)
```

The device responds with `ACK` (0x06) after each packet.

**Critical**: The sequence ID must be continuous across all `write_block()` calls.
Resetting it to 1 for each file causes the device to silently discard writes.

### DTR/RTS Auto-Reset

The auto-reset sequence enters UART download mode without physical button presses:

```
set_dtr_rts(0x2)  ->  EN LOW (hold reset)          ->  500ms
set_dtr_rts(0x1)  ->  TX_LOG LOW (download mode)    ->  200ms
set_dtr_rts(0x3)  ->  Both HIGH (release)            ->  500ms
```

Signal encoding (matching the C++ convention, inverted for active-low RS-232):
- Bit 0 = 1: RTS inactive (high)
- Bit 1 = 1: DTR inactive (high)

---

## Post-Build Image Generation

After linking `application.axf`, the postbuild tool generates the firmware image:

```
application.axf
      |
      |  arm-none-eabi-nm -> application.map
      |  arm-none-eabi-objdump -> application.asm
      |
      |  arm-none-eabi-objcopy -j .ram_image2.* -> ram_2.r.bin
      |  arm-none-eabi-objcopy -j .xip_image2.* -> xip_image2.bin
      |  arm-none-eabi-objcopy -j .psram_image2.* -> psram_2.r.bin
      |
      |  pick (extract address ranges)
      |  pad  (align to 4096 bytes)
      |
      |  concat: xip_image2.p.bin + ram_2.p.bin + psram_2.p.bin -> km4_image2_all.bin
      |  concat: km0_image2_all.bin + km4_image2_all.bin -> km0_km4_image2.bin
      v
  km0_km4_image2.bin  (final firmware image)
```

The postbuild tool runs with `cwd=TOOLS_DIR` because it needs to find:
- `tools/{windows,linux,macos}/pick` and `pad` utilities
- `bsp/image/` directory for km0 base images
- `cygwin1.dll` (Windows only)

Toolchain paths are passed with forward slashes even on Windows to avoid
`cmd.exe` interpreting `\"` as an escaped quote.

---

## Project Example

The `project-example/` directory provides a ready-to-use PlatformIO project.

### platformio.ini

```ini
[env]
platform = file://C:/Project/ameba-arduino-d/platformio/platform-amebad
framework = arduino
platform_packages =
    framework-arduinoamebad @ symlink://C:/Project/ameba-arduino-d
monitor_speed = 115200
upload_speed = 1500000

[env:bw16]
board = rtl8720dn_bw16
```

Key points:
- `platform = file://...` loads the platform from a local directory instead
  of the PlatformIO registry. For distribution, this becomes a git URL or
  registry reference.
- `framework-arduinoamebad @ symlink://...` makes PlatformIO use the local
  repo as the framework package. This avoids copying the SDK and allows
  in-place development.

### Building and Flashing

```bash
# Build
pio run -e bw16

# Upload (specify serial port)
pio run -e bw16 -t upload --upload-port COM31

# Monitor serial output
pio device monitor -b 115200 -p COM31
```

---

## Mapping from Arduino IDE to PlatformIO

| Arduino IDE Concept      | PlatformIO Equivalent                        |
|--------------------------|----------------------------------------------|
| `boards.txt`             | `boards/*.json` (one file per board)          |
| `platform.txt`           | `builder/main.py` + `builder/frameworks/arduino.py` |
| `programmers.txt`        | Upload configuration in board JSON + main.py  |
| Tools menu entries       | Board JSON fields (`upload.speed`, `upload.auto_mode`) |
| `tools/` (upload binary) | `builder/upload_amebad.py` (Python script)   |
| `package_*_index.json`   | `platform.json` (platform manifest)           |

### Compiler Flag Translation

| platform.txt flag                         | PlatformIO SCons variable |
|-------------------------------------------|---------------------------|
| `compiler.c.flags=-march=armv8-m.main+dsp`| `env.Append(CCFLAGS=[...])` |
| `compiler.cpp.flags=-std=c++11`           | `env.Append(CXXFLAGS=[...])` |
| `compiler.c.elf.flags=-Wl,--gc-sections`  | `env.Append(LINKFLAGS=[...])` |
| `compiler.ameba.c.include=-I{path}`       | `env.Append(CPPPATH=[...])` |
| `compiler.ameba.c.flags=-DARDUINO_SDK`     | `env.Append(CPPDEFINES=[...])` |
| `compiler.ameba.ar.list=-llib_wlan`        | `env.Append(LIBS=[...])` |
| `compiler.c.elf.extra_flags=-Wl,-wrap,malloc` | `env.Append(LINKFLAGS=["-Wl,-wrap,malloc"])` |

---

## Cross-Platform Considerations

### Build (Compile + Link)

Fully cross-platform. The ARM GCC toolchain is provided by PlatformIO as a
pre-built package for all three platforms.

### Post-Build Image Generation

Each platform uses its own native binary:
- Windows: `postbuild_img2_arduino_windows.exe` (+ `cygwin1.dll`)
- macOS: `postbuild_img2_arduino_macos`
- Linux: `postbuild_img2_arduino_linux`

These are pre-compiled C++ tools shipped with the Arduino SDK. They are
functionally identical across platforms.

### Upload (Flashing)

The Python flasher (`upload_amebad.py`) is fully cross-platform, using only
`pyserial` which is bundled with PlatformIO. This replaces three separate
C++ upload binaries:

| Platform | Original Tool                 | Size     | Status      |
|----------|-------------------------------|----------|-------------|
| Windows  | `upload_image_tool_windows.exe` | 993 KB | Full implementation |
| Linux    | `upload_dap_linux`              | 35 KB  | Broken (missing `amebad_image_tool` dependency) |
| macOS    | `upload_dap_macos`              | 72 KB  | Broken (missing `amebad_image_tool` dependency) |

The Python flasher solved the Linux/macOS upload problem entirely.

---

## Key Technical Decisions

### 1. Split Builder Scripts

The build logic is split into two files:
- `main.py` (platform-level): toolchain, upload, post-build
- `frameworks/arduino.py` (framework-level): SDK configuration

This follows PlatformIO's architecture where platforms can support multiple
frameworks. If a different framework (e.g., FreeRTOS-only, no Arduino) were
added, it would get its own script without touching `main.py`.

### 2. Python Flasher Over C++ Binaries

The original C++ upload tools were platform-specific and the Linux/macOS
versions were non-functional. A single Python script using `pyserial` provides:
- Cross-platform support with zero native dependencies
- Easier debugging and modification
- No Cygwin dependency on Windows

### 3. Framework as Symlink

During development, the framework package is referenced via
`symlink://C:/Project/ameba-arduino-d`. This avoids copying the ~500 MB SDK
and allows editing SDK files in-place. For distribution, this would be replaced
with a git URL or PlatformIO registry reference.

### 4. No Separate Upload Tool Package

Unlike some PlatformIO platforms that ship upload tools as separate packages
(e.g., `tool-esptoolpy` for ESP32), the AmebaD upload tools are:
- Python flasher: lives in `builder/upload_amebad.py` (part of the platform)
- Postbuild binary + flashloader bins: live in the framework package

This simplifies package management at the cost of tighter coupling.

### 5. Continuous Sequence ID Across Writes

The UART flash protocol uses a sequence ID in each 1KB write packet. The
C++ reference implementation uses a single incrementing counter across all
three flash images. If the sequence ID resets between files, the device
silently discards the writes (the erase succeeds but the flash region
remains 0xFF). The Python flasher passes `seq_id` between `write_block()`
calls to maintain continuity.

---

## Known Issues and Workarounds

### `__file__` Not Available in SCons Scripts

SCons loads builder scripts via `exec()`, so `__file__` is undefined. Use
`platform.get_dir()` to resolve paths relative to the platform installation.

### Postbuild Tool Requires `cwd=TOOLS_DIR`

The postbuild executable uses relative paths internally (e.g.,
`./tools/windows/pick.exe`). It must be run with `cwd` set to the tools
directory, not the build output directory.

### Toolchain Path Quoting on Windows

When passing the toolchain `bin/` path to the postbuild tool, use forward
slashes (`/`) instead of backslashes. The tool concatenates this path with
executable names like `arm-none-eabi-nm.exe`. With a trailing backslash,
`cmd.exe` interprets `\"` as an escaped quote:
```
"C:\...\bin\"arm-none-eabi-nm.exe"   <-- broken
"C:/.../bin/"arm-none-eabi-nm.exe"   <-- works
```

### Output ELF Must Be Named `application.axf`

The postbuild tool internally references `application.axf` by hardcoded name.
Set `PROGNAME="application"` in the SCons environment so PlatformIO produces
`application.axf` instead of the default `program.axf`.

### PlatformIO Platform Caching

PlatformIO copies `file://` platforms to `~/.platformio/platforms/amebad/`.
During development, delete this cache after modifying platform files:
```
# Windows
Remove-Item -Recurse -Force ~/.platformio/platforms/amebad

# Linux/macOS
rm -rf ~/.platformio/platforms/amebad
```

### Struct Overlap in Verify Command

The C++ code constructs the verify command with overlapping `uint32_t` writes:
```c
*(uint32_t *)&buf[1] = addr;    // bytes 1-4
*(uint32_t *)&buf[4] = size;    // bytes 4-7 (overwrites byte 4)
write(fd, buf, 7);              // only 7 bytes sent
```
In Python, this is replicated using an 8-byte buffer and slicing to 7:
```python
cmd = bytearray(8)
struct.pack_into("<I", cmd, 1, addr)
struct.pack_into("<I", cmd, 4, size)
ser.write(bytes(cmd[:7]))
```

---

## Adding a New Board

1. Create `boards/<board_id>.json`:

```json
{
  "build": {
    "core": "ambd",
    "cpu": "cortex-m33",
    "extra_flags": "-mthumb -DCORE_<MCU> -DBOARD_<NAME>",
    "f_cpu": "200000000L",
    "mcu": "<mcu_model>",
    "variant": "<variant_dir_name>",
    "ldscript": "amebad_img2_is_arduino_std.ld"
  },
  "debug": {
    "jlink_device": "Cortex-M33",
    "default_tool": "jlink",
    "onboard_tools": ["jlink"]
  },
  "frameworks": ["arduino"],
  "name": "Board Display Name",
  "upload": {
    "maximum_ram_size": 524288,
    "maximum_size": 2097152,
    "protocol": "serial",
    "speed": 1500000,
    "auto_mode": "Disable",
    "require_upload_port": true
  }
}
```

2. Ensure a matching variant directory exists in `Arduino_package/hardware/variants/<variant>/`
   with `variant.h`, `variant.cpp`, and pin definitions.

3. Add the board to `platform.json`'s `boards` array.

4. Add an environment section to `platformio.ini`:
```ini
[env:my_board]
board = <board_id>
```

5. Set `auto_mode` to `"Enable"` if the board supports DTR/RTS auto-reset
   (requires appropriate circuit on the board connecting DTR to EN and RTS
   to the download mode pin).
