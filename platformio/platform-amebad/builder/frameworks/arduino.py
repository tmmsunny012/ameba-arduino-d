"""
AmebaD Arduino framework configuration script.

Loaded by PlatformIO's BuildFrameworks() when `framework = arduino`.
This script:
  1. Resolves the Arduino SDK directory layout
  2. Configures compiler flags, defines, and include paths
  3. Configures linker flags and precompiled libraries
  4. Builds the Arduino core and variant as static libraries

Translation mapping from platform.txt:
  compiler.c.flags           -> CCFLAGS + CFLAGS
  compiler.cpp.flags         -> CCFLAGS + CXXFLAGS
  compiler.c.elf.flags       -> LINKFLAGS
  compiler.c.elf.extra_flags -> LINKFLAGS  (wrap symbols)
  compiler.ameba.c.include   -> CPPPATH
  compiler.ameba.c.flags     -> CPPDEFINES
  compiler.ameba.ar.list     -> LIBS + LIBPATH
"""

import os
import sys
from os.path import isdir, join

from SCons.Script import DefaultEnvironment

env = DefaultEnvironment()
platform = env.PioPlatform()
board = env.BoardConfig()

# ---------------------------------------------------------------------------
# Resolve SDK directory
# ---------------------------------------------------------------------------
FRAMEWORK_DIR = platform.get_package_dir("framework-arduinoamebad")
assert FRAMEWORK_DIR and isdir(FRAMEWORK_DIR), (
    "Could not find framework-arduinoamebad package."
)

# Auto-detect layout: full repo clone vs hardware-only
if isdir(join(FRAMEWORK_DIR, "Arduino_package", "hardware")):
    SDK_DIR = join(FRAMEWORK_DIR, "Arduino_package", "hardware")
elif isdir(join(FRAMEWORK_DIR, "cores")):
    SDK_DIR = FRAMEWORK_DIR
else:
    sys.stderr.write(
        "Error: Cannot locate Arduino SDK cores in: %s\n" % FRAMEWORK_DIR
    )
    env.Exit(1)

CORE_DIR = join(SDK_DIR, "cores", board.get("build.core", "ambd"))
VARIANT_DIR = join(SDK_DIR, "variants", board.get("build.variant", "rtl8722dm"))
COMMON_LIBS_DIR = join(SDK_DIR, "variants", "common_libs")
SYSTEM_DIR = join(SDK_DIR, "system")
LIBRARIES_DIR = join(SDK_DIR, "libraries")

TOOLCHAIN_DIR = platform.get_package_dir("toolchain-gccarmnoneeabi")
TOOLCHAIN_LIB = join(TOOLCHAIN_DIR, "lib")

# ---------------------------------------------------------------------------
# Architecture flags (from platform.txt compiler.c.flags)
# ---------------------------------------------------------------------------
ARCH_FLAGS = [
    "-march=armv8-m.main+dsp",
    "-mthumb",
    "-mcmse",
    "-mfloat-abi=hard",
    "-mfpu=fpv5-sp-d16",
    "-mcpu=%s" % board.get("build.cpu", "cortex-m33"),
]

COMMON_FLAGS = [
    "-O2",
    "-ffunction-sections",
    "-fdata-sections",
    "-fstack-usage",
    "-nostartfiles",
    "-nodefaultlibs",
    "-nostdlib",
    "-D__FPU_PRESENT",
    "-Wall",
    "-Wpointer-arith",
    "-Wundef",
    "-Wno-write-strings",
    "-Wno-maybe-uninitialized",
    "-Wextra",
    "-MMD",
]

C_ONLY_FLAGS = ["-Wstrict-prototypes"]
CXX_ONLY_FLAGS = ["-std=c++11", "-fno-use-cxa-atexit"]

# ---------------------------------------------------------------------------
# Preprocessor defines (from compiler.ameba.c.flags)
# ---------------------------------------------------------------------------
AMEBA_DEFINES = [
    "ARDUINO_SDK",
    "CONFIG_PLATFORM_8721D",
    "CONFIG_USE_MBEDTLS_ROM_ALG",
    "CONFIG_FUNCION_O0_OPTIMIZE",
    ("DM_ODM_SUPPORT_TYPE", "32"),
]

# ---------------------------------------------------------------------------
# SDK include paths (from compiler.ameba.c.include)
# {ameba.sdkpath} = system/ directory
# ---------------------------------------------------------------------------
SDK_INCLUDE_DIRS = [
    ".",
    join(SYSTEM_DIR, "project", "realtek_amebaD_va0_example", "inc", "inc_hp"),
    join(SYSTEM_DIR, "component", "os", "freertos"),
    join(SYSTEM_DIR, "component", "os", "freertos", "freertos_v10.2.0", "Source", "include"),
    join(SYSTEM_DIR, "component", "os", "freertos", "freertos_v10.2.0", "Source", "portable", "GCC", "ARM_CM33", "non_secure"),
    join(SYSTEM_DIR, "component", "os", "os_dep", "include"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "misc"),
    join(SYSTEM_DIR, "component", "common", "api", "network", "include"),
    join(SYSTEM_DIR, "component", "common", "api"),
    join(SYSTEM_DIR, "component", "common", "api", "at_cmd"),
    join(SYSTEM_DIR, "component", "common", "api", "platform"),
    join(SYSTEM_DIR, "component", "common", "api", "wifi"),
    join(SYSTEM_DIR, "component", "common", "api", "wifi", "rtw_wpa_supplicant", "src"),
    join(SYSTEM_DIR, "component", "common", "api", "wifi", "rtw_wpa_supplicant", "src", "crypto"),
    join(SYSTEM_DIR, "component", "common", "application"),
    join(SYSTEM_DIR, "component", "common", "media", "framework"),
    join(SYSTEM_DIR, "component", "common", "example"),
    join(SYSTEM_DIR, "component", "common", "example", "wlan_fast_connect"),
    join(SYSTEM_DIR, "component", "common", "mbed", "api"),
    join(SYSTEM_DIR, "component", "common", "mbed", "hal"),
    join(SYSTEM_DIR, "component", "common", "mbed", "hal_ext"),
    join(SYSTEM_DIR, "component", "common", "mbed", "targets", "hal", "rtl8721d"),
    join(SYSTEM_DIR, "component", "common", "network"),
    join(SYSTEM_DIR, "component", "common", "network", "lwip", "lwip_v2.0.2", "port", "realtek", "freertos"),
    join(SYSTEM_DIR, "component", "common", "network", "lwip", "lwip_v2.0.2", "src", "include"),
    join(SYSTEM_DIR, "component", "common", "network", "lwip", "lwip_v2.0.2", "src", "include", "lwip"),
    join(SYSTEM_DIR, "component", "common", "network", "lwip", "lwip_v2.0.2", "port", "realtek"),
    join(SYSTEM_DIR, "component", "common", "test"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "cmsis"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "fwlib"),
    join(SYSTEM_DIR, "component", "common", "drivers", "wlan", "realtek", "include"),
    join(SYSTEM_DIR, "component", "common", "drivers", "wlan", "realtek", "src", "osdep"),
    join(SYSTEM_DIR, "component", "common", "drivers", "wlan", "realtek", "src", "hci"),
    join(SYSTEM_DIR, "component", "common", "network", "ssl", "ssl_ram_map", "rom"),
    join(SYSTEM_DIR, "component", "common", "utilities"),
    join(SYSTEM_DIR, "component", "common", "video", "v4l2", "inc"),
    join(SYSTEM_DIR, "component", "common", "media", "rtp_codec"),
    join(SYSTEM_DIR, "component", "common", "file_system", "fatfs"),
    join(SYSTEM_DIR, "component", "common", "file_system", "fatfs", "r0.10c", "include"),
    join(SYSTEM_DIR, "component", "common", "file_system", "ftl"),
    join(SYSTEM_DIR, "component", "common", "drivers", "sdio", "realtek", "sdio_host", "inc"),
    join(SYSTEM_DIR, "component", "common", "audio"),
    join(SYSTEM_DIR, "component", "common", "drivers", "i2s"),
    join(SYSTEM_DIR, "component", "common", "application", "xmodem"),
    join(SYSTEM_DIR, "component", "common", "network", "mDNS"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "fwlib", "include"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "swlib", "string"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "app", "monitor", "include"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "app", "xmodem"),
    join(SYSTEM_DIR, "component", "common", "network", "ssl", "mbedtls-2.4.0", "include"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "board", "amebad", "lib"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "board", "amebad", "src"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "board", "amebad", "src", "vendor_cmd"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "board", "common", "inc"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "example", "bt_config"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "app"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "bluetooth", "gap"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "bluetooth", "profile"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "bluetooth", "profile", "client"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "bluetooth", "profile", "server"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "os"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "platform"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "inc", "stack"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "example", "ble_central"),
    join(SYSTEM_DIR, "component", "common", "bluetooth", "realtek", "sdk", "example", "ble_peripheral"),
    join(SYSTEM_DIR, "component", "common", "drivers", "ir", "protocol"),
    join(SYSTEM_DIR, "component", "common", "drivers", "wlan", "realtek", "src", "core", "option"),
    join(SYSTEM_DIR, "component", "common", "drivers", "wlan", "realtek", "src", "hal"),
    join(SYSTEM_DIR, "component", "common", "drivers", "wlan", "realtek", "src", "hal", "phydm"),
    join(SYSTEM_DIR, "component", "common", "drivers", "si"),
    join(SYSTEM_DIR, "component", "common", "drivers", "usb", "common"),
    join(SYSTEM_DIR, "component", "common", "drivers", "usb", "device", "cdc_acm"),
    join(SYSTEM_DIR, "component", "common", "drivers", "usb", "device", "core"),
    join(SYSTEM_DIR, "component", "common", "drivers", "usb", "device", "hid"),
    join(SYSTEM_DIR, "component", "soc", "realtek", "amebad", "fwlib", "usb_otg", "device", "inc"),
    join(SYSTEM_DIR, "component", "common", "file_system", "dct"),
]

SDK_INCLUDE_PATHS = [d for d in SDK_INCLUDE_DIRS if isdir(d)]

# ---------------------------------------------------------------------------
# Precompiled libraries (from compiler.ameba.ar.list)
# ---------------------------------------------------------------------------
# Libraries with "lib_" prefix have the standard "lib" prefix in their .a filename
# (e.g., lib_cmsis_dsp -> liblib_cmsis_dsp.a, found by -llib_cmsis_dsp).
# btgap.a does NOT follow this convention, so we use -l:btgap.a (colon syntax).
PRECOMPILED_LIBS = [
    "lib_cmsis_dsp", "lib_coap", "lib_dct", "lib_eap",
    "lib_httpc", "lib_httpd", "lib_m4a_self", "lib_mdns",
    "lib_tftp", "lib_usbd", "lib_usbh", "lib_user",
    "lib_websocket", "lib_wlan", "lib_wps",
    "lib_arduino", "lib_arduino_mbedtls240", "lib_pmc_hp", "lib_pmc_lp",
]

# Libraries that don't follow the lib<name>.a naming convention.
# These need to be linked with the full filename via LINKFLAGS.
PRECOMPILED_LIBS_EXACT = [
    "btgap.a",
]

# ---------------------------------------------------------------------------
# Linker wrap symbols (from compiler.c.elf.extra_flags)
# ---------------------------------------------------------------------------
WRAP_SYMBOLS = [
    "strcat", "strchr", "strcmp", "strncmp", "strcpy", "strncpy",
    "strlen", "strnlen", "strncat", "strpbrk", "strstr", "strtok",
    "strsep", "strtoll", "strtoul", "strtoull", "atoi",
    "malloc", "free", "realloc",
    "memcmp", "memcpy", "memmove", "memset",
]

# ---------------------------------------------------------------------------
# Resolve multilib library paths for hard-float v8-m.main
# ---------------------------------------------------------------------------

def _get_lib_paths():
    """Build the list of library search paths with correct multilib ordering."""
    paths = [COMMON_LIBS_DIR]

    # ARM newlib/libstdc++ multilib for v8-m.main + FPU hard float
    multilib_syslib = join(TOOLCHAIN_DIR, "arm-none-eabi", "lib",
                           "thumb", "v8-m.main+fp", "hard")
    if isdir(multilib_syslib):
        paths.append(multilib_syslib)

    # GCC multilib (libgcc) - find the version directory dynamically
    gcc_lib_base = join(TOOLCHAIN_DIR, "lib", "gcc", "arm-none-eabi")
    if isdir(gcc_lib_base):
        for ver in sorted(os.listdir(gcc_lib_base), reverse=True):
            multilib_gcc = join(gcc_lib_base, ver, "thumb", "v8-m.main+fp", "hard")
            if isdir(multilib_gcc):
                paths.append(multilib_gcc)
                break

    # Fallback generic paths (lower priority)
    paths.append(TOOLCHAIN_LIB)
    paths.append(join(TOOLCHAIN_DIR, "arm-none-eabi", "lib"))
    return paths


# ---------------------------------------------------------------------------
# Apply settings to environment
# ---------------------------------------------------------------------------

env.Append(
    CCFLAGS=ARCH_FLAGS + COMMON_FLAGS,
    CFLAGS=C_ONLY_FLAGS,
    CXXFLAGS=CXX_ONLY_FLAGS,
    ASFLAGS=["-c", "-g", "-x", "assembler-with-cpp"] + ARCH_FLAGS,

    CPPDEFINES=[
        ("F_CPU", board.get("build.f_cpu", "200000000L")),
        ("ARDUINO", 10812),
        "ARDUINO_AMEBA",
        ("ARDUINO_ARCH_AMBED", 1),
    ] + AMEBA_DEFINES,

    CPPPATH=[
        CORE_DIR,
        VARIANT_DIR,
    ] + SDK_INCLUDE_PATHS,

    LINKFLAGS=[
        "-O2",
    ] + ARCH_FLAGS + [
        "-nostartfiles",
        "-specs=nosys.specs",
        "-Wl,--gc-sections",
        "-Wl,--cref",
        "-Wl,--build-id=none",
        "-Wl,--no-enum-size-warning",
        "-Wl,--warn-common",
    ] + ["-Wl,-wrap,%s" % s for s in WRAP_SYMBOLS],

    LIBPATH=_get_lib_paths(),

    LIBS=PRECOMPILED_LIBS + ["m", "stdc++"],

    LIBSOURCE_DIRS=[LIBRARIES_DIR],
)

# Link btgap.a using -l:filename.a syntax (non-standard naming)
for lib_file in PRECOMPILED_LIBS_EXACT:
    env.Append(LINKFLAGS=["-l:%s" % lib_file])

# Board-specific extra flags
board_extra_flags = board.get("build.extra_flags", "").split()
if board_extra_flags:
    env.Append(CCFLAGS=board_extra_flags)

# Linker script - use LDSCRIPT_PATH so PIO's BuildProgram() handles -T
# (avoids double-inclusion if PIO also injects -T)
ldscript = board.get("build.ldscript", "amebad_img2_is_arduino_std.ld")
env.Replace(LDSCRIPT_PATH=join(COMMON_LIBS_DIR, ldscript))

# ---------------------------------------------------------------------------
# Build Arduino core and variant as static libraries
# ---------------------------------------------------------------------------

libs = []

libs.append(env.BuildLibrary(
    join("$BUILD_DIR", "FrameworkArduino"),
    CORE_DIR,
))

if isdir(VARIANT_DIR):
    libs.append(env.BuildLibrary(
        join("$BUILD_DIR", "FrameworkArduinoVariant"),
        VARIANT_DIR,
    ))

env.Prepend(LIBS=libs)
