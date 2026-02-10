"""
AmebaD platform build script (entry point).

This is the platform-level SConscript loaded by PlatformIO's builder as
$BUILD_SCRIPT. It configures the toolchain, upload tool, and then calls
env.BuildProgram() which internally calls BuildFrameworks() to load the
framework-specific script (builder/frameworks/arduino.py).
"""

import os
import sys
from os.path import isdir, isfile, join

from SCons.Script import (
    AlwaysBuild,
    Default,
    DefaultEnvironment,
)

env = DefaultEnvironment()
platform = env.PioPlatform()
board = env.BoardConfig()

# ---------------------------------------------------------------------------
# Toolchain paths
# ---------------------------------------------------------------------------
TOOLCHAIN_DIR = platform.get_package_dir("toolchain-gccarmnoneeabi")
TOOLCHAIN_BIN = join(TOOLCHAIN_DIR, "bin")
TOOLCHAIN_LIB = join(TOOLCHAIN_DIR, "lib")

# ---------------------------------------------------------------------------
# Toolchain commands
# ---------------------------------------------------------------------------
env.Replace(
    AR="arm-none-eabi-ar",
    AS="arm-none-eabi-as",
    CC="arm-none-eabi-gcc",
    CXX="arm-none-eabi-g++",
    GDB="arm-none-eabi-gdb",
    OBJCOPY="arm-none-eabi-objcopy",
    RANLIB="arm-none-eabi-ranlib",
    SIZETOOL="arm-none-eabi-size",
    STRIP="arm-none-eabi-strip",

    ARFLAGS=["rcs"],

    SIZEPROGREGEXP=r"^(?:\.text|\.data|\.rodata|\.text.align|\.ARM.exidx)\s+(\d+).*",
    SIZEDATAREGEXP=r"^(?:\.data|\.bss|\.noinit)\s+(\d+).*",
    SIZECHECKCMD="$SIZETOOL -A -d $SOURCES",
    SIZEPRINTCMD="$SIZETOOL -B -d $SOURCES",

    PROGNAME="application",
    PROGSUFFIX=".axf",
)

# ---------------------------------------------------------------------------
# Resolve framework paths for upload tools
# ---------------------------------------------------------------------------
FRAMEWORK_DIR = platform.get_package_dir("framework-arduinoamebad") or ""

TOOLS_DIR = None
if isdir(FRAMEWORK_DIR):
    if isdir(join(FRAMEWORK_DIR, "Arduino_package", "hardware")):
        _base = join(FRAMEWORK_DIR, "Arduino_package")
    else:
        _base = os.path.dirname(FRAMEWORK_DIR)

    if sys.platform == "win32":
        _candidate = join(_base, "ameba_d_tools_windows")
    elif sys.platform == "darwin":
        _candidate = join(_base, "ameba_d_tools_macos")
    else:
        _candidate = join(_base, "ameba_d_tools_linux")
    if isdir(_candidate):
        TOOLS_DIR = _candidate

# ---------------------------------------------------------------------------
# Post-build: generate firmware image
# ---------------------------------------------------------------------------

def postbuild_image(target, source, env):
    if not TOOLS_DIR or not isdir(TOOLS_DIR):
        print("Warning: AmebaD tools directory not found. Skipping image generation.")
        return

    # In SCons post-actions, target[0] is the built file (program.axf)
    axf_path = str(target[0])

    if sys.platform == "win32":
        postbuild = join(TOOLS_DIR, "postbuild_img2_arduino_windows.exe")
    elif sys.platform == "darwin":
        postbuild = join(TOOLS_DIR, "postbuild_img2_arduino_macos")
    else:
        postbuild = join(TOOLS_DIR, "postbuild_img2_arduino_linux")

    if not isfile(postbuild):
        print("Warning: postbuild tool not found at: %s" % postbuild)
        return

    # The postbuild tool uses system() calls internally and needs to find
    # cygwin1.dll and helper tools relative to TOOLS_DIR.
    import subprocess

    axf_abs = os.path.abspath(axf_path)

    # The tool concatenates the toolchain path with exe names like:
    #   "path_arm_none_eabi_gcc" + "arm-none-eabi-nm.exe"
    # Using forward slashes avoids Windows cmd.exe interpreting \" as escaped quote.
    toolchain_bin_fwd = os.path.abspath(TOOLCHAIN_BIN).replace("\\", "/") + "/"
    tools_dir_fwd = os.path.abspath(TOOLS_DIR).replace("\\", "/")

    # The 4th arg is the symbol blacklist file path (optional, can be empty)
    sym_bklist = ""
    variant_dir = env.get("BUILD_DIR", "")
    if variant_dir:
        candidate = join(str(variant_dir), "sym_bklist.txt")
        if isfile(candidate):
            sym_bklist = candidate

    print("Generating firmware image...")
    result = None
    try:
        result = subprocess.run(
            [postbuild, tools_dir_fwd, axf_abs, toolchain_bin_fwd, sym_bklist],
            cwd=TOOLS_DIR,
            timeout=120,
        )
        ret = result.returncode
    except Exception as e:
        print("Warning: postbuild tool error: %s" % str(e))
        ret = 1
    if ret:
        print("Warning: postbuild image generation returned code %d" % ret)
    else:
        img_bin = join(TOOLS_DIR, "km0_km4_image2.bin")
        build_dir = os.path.dirname(axf_abs)
        if isfile(img_bin):
            import shutil
            dest = join(build_dir, "km0_km4_image2.bin")
            shutil.copy2(img_bin, dest)
            print("Firmware image: %s" % dest)

# ---------------------------------------------------------------------------
# Upload configuration (cross-platform Python flasher)
# ---------------------------------------------------------------------------

upload_speed = board.get("upload.speed", "1500000")
auto_mode = board.get("upload.auto_mode", "Disable")

UPLOAD_SCRIPT = join(platform.get_dir(), "builder", "upload_amebad.py")

if TOOLS_DIR and isdir(TOOLS_DIR) and isfile(UPLOAD_SCRIPT):
    auto_flag = "--auto" if auto_mode == "Enable" else ""
    env.Replace(
        UPLOADCMD=(
            '"$PYTHONEXE" "%s" "%s" "$UPLOAD_PORT" '
            '--baudrate=%s %s --verbose=0'
        ) % (UPLOAD_SCRIPT, TOOLS_DIR, upload_speed, auto_flag),
    )
else:
    env.Replace(
        UPLOADCMD="echo Upload tool not found. Please install ameba_d_tools.",
    )

# ---------------------------------------------------------------------------
# Build program (this triggers BuildFrameworks -> arduino.py, then links)
# ---------------------------------------------------------------------------

target_elf = env.BuildProgram()

# Post-build image generation hook
env.AddPostAction(target_elf, postbuild_image)

# Upload target
upload_action = env.Alias("upload", target_elf, env.get("UPLOADCMD"))
AlwaysBuild(upload_action)

Default([target_elf])
