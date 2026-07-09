#!/usr/bin/env python3
"""Generate MCU build, flash, and SEGGER Ozone helper files."""

from __future__ import annotations

import argparse
import os
import re
import stat
import sys
from pathlib import Path


DEFAULT_SEARCH_DIRS = (
    "inc",
    "include",
    "src",
    "source",
    "Core/Inc",
    "Core/Src",
    "Drivers/CMSIS/Include",
    "Drivers/CMSIS/Device",
    "Drivers/STM32F4xx_HAL_Driver/Inc",
    "Drivers/STM32F4xx_HAL_Driver/Src",
    "Libraries",
    "Libraries/CMSIS",
    "Libraries/CMSIS/Include",
    "Libraries/CMSIS/Device",
    "Libraries/STM32F4xx_StdPeriph_Driver/inc",
    "Libraries/STM32F4xx_StdPeriph_Driver/src",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate build.sh, flash.sh, and jdebug/<target>_debug.jdebug for an MCU CMake project."
    )
    parser.add_argument("--project-root", default=".", help="Project root directory. Default: current directory")
    parser.add_argument("--target-name", help="Firmware output basename. Inferred from CMakeLists.txt when omitted")
    parser.add_argument("--toolchain-file", help="CMake toolchain file path. Inferred from cmake/arm-none-eabi.cmake when present")
    parser.add_argument("--cmake-generator", default="Unix Makefiles", help="CMake generator. Default: Unix Makefiles")
    parser.add_argument("--jlink-device", required=True, help="SEGGER J-Link device name, for example GD32F425RE")
    parser.add_argument("--probe-sn", default="", help="Optional J-Link probe serial for Ozone and flash.sh default")
    parser.add_argument("--flash-addr", default="0x08000000", help="Application vector table / flash base address")
    parser.add_argument("--svd", default="$(InstallDir)/Config/CPU/Cortex-M4F.svd", help="Ozone SVD file")
    parser.add_argument("--target-if", default="SWD", help="Target interface. Default: SWD")
    parser.add_argument("--jlink-speed", default="4000", help="J-Link flash speed. Default: 4000")
    parser.add_argument("--ozone-speed", default="4 MHz", help="Ozone target interface speed. Default: 4 MHz")
    parser.add_argument("--jdebug-dir", default="jdebug", help="Ozone project directory. Default: jdebug")
    parser.add_argument("--jdebug-name", help="Ozone project filename. Default: <target>_debug.jdebug")
    parser.add_argument("--search-path", action="append", default=[], help="Extra Ozone source search path; may repeat")
    parser.add_argument("--no-gitignore", action="store_true", help="Do not update .gitignore")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing generated files")
    return parser.parse_args()


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def strip_cmake_token(value: str) -> str:
    value = value.strip().strip('"').strip("'")
    if value.endswith(".elf"):
        value = value[:-4]
    return value


def infer_target_name(root: Path) -> str | None:
    cmake = read_text(root / "CMakeLists.txt")
    if not cmake:
        return None

    patterns = (
        r"set\s*\(\s*TARGET_NAME\s+([^\s\)]+)",
        r"add_executable\s*\(\s*([A-Za-z0-9_.-]+)(?:\.elf)?\s",
        r"project\s*\(\s*([A-Za-z0-9_.-]+)",
    )
    for pattern in patterns:
        match = re.search(pattern, cmake, re.IGNORECASE)
        if match:
            target = strip_cmake_token(match.group(1))
            if target and not target.startswith("${"):
                return target
    return None


def infer_toolchain_file(root: Path, explicit: str | None) -> str:
    if explicit:
        if os.path.isabs(explicit) or explicit.startswith("${ROOT_DIR}/"):
            return explicit
        return "${ROOT_DIR}/" + explicit.lstrip("./")
    candidate = root / "cmake" / "arm-none-eabi.cmake"
    if candidate.exists():
        return "${ROOT_DIR}/cmake/arm-none-eabi.cmake"
    return ""


def write_file(path: Path, content: str, overwrite: bool, executable: bool = False) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"Refusing to overwrite existing file: {path} (pass --overwrite)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    if executable:
        current = path.stat().st_mode
        path.chmod(current | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def shell_quote(value: str) -> str:
    return value.replace('"', '\\"')


def render_build_sh(target_name: str, toolchain_file: str, generator: str) -> str:
    toolchain = shell_quote(toolchain_file)
    return f"""#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
TARGET_NAME="{target_name}"
TOOLCHAIN_FILE="{toolchain}"
CMAKE_GENERATOR="{shell_quote(generator)}"
JOBS="${{JOBS:-$(nproc 2>/dev/null || echo 4)}}"

usage() {{
    cat <<EOF
Usage: $0 -d|-r

Options:
  -d, --debug      Build Debug firmware into build-debug/
  -r, --release    Build Release firmware into build-release/

Environment:
  JOBS=N           Parallel build jobs, default: nproc
EOF
}}

if [[ $# -ne 1 ]]; then
    usage >&2
    exit 2
fi

case "$1" in
    -d|--debug)
        BUILD_TYPE="Debug"
        BUILD_DIR="${{ROOT_DIR}}/build-debug"
        ;;
    -r|--release)
        BUILD_TYPE="Release"
        BUILD_DIR="${{ROOT_DIR}}/build-release"
        ;;
    -h|--help)
        usage
        exit 0
        ;;
    *)
        usage >&2
        exit 2
        ;;
esac

CMAKE_ARGS=(
    -S "${{ROOT_DIR}}"
    -B "${{BUILD_DIR}}"
    -G "${{CMAKE_GENERATOR}}"
    -DCMAKE_BUILD_TYPE="${{BUILD_TYPE}}"
)

if [[ -n "${{TOOLCHAIN_FILE}}" ]]; then
    CMAKE_ARGS+=("-DCMAKE_TOOLCHAIN_FILE=${{TOOLCHAIN_FILE}}")
fi

cmake "${{CMAKE_ARGS[@]}}"
cmake --build "${{BUILD_DIR}}" -j "${{JOBS}}"

cat <<EOF

${{BUILD_TYPE}} build complete:
  ${{BUILD_DIR}}/${{TARGET_NAME}}.elf
  ${{BUILD_DIR}}/${{TARGET_NAME}}.hex
  ${{BUILD_DIR}}/${{TARGET_NAME}}.bin
EOF
"""


def render_flash_sh(target_name: str, jlink_device: str, probe_sn: str, target_if: str, speed: str) -> str:
    probe_default = shell_quote(probe_sn)
    return f"""#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
TARGET_NAME="{target_name}"
JLINK_DEVICE="${{JLINK_DEVICE:-{shell_quote(jlink_device)}}}"
JLINK_IF="${{JLINK_IF:-{shell_quote(target_if)}}}"
JLINK_SPEED="${{JLINK_SPEED:-{shell_quote(speed)}}}"
JLINK_PROBE_SN="${{JLINK_PROBE_SN:-{probe_default}}}"

usage() {{
    cat <<EOF
Usage: $0 -d|-r

Options:
  -d, --debug      Flash build-debug/${{TARGET_NAME}}.elf
  -r, --release    Flash build-release/${{TARGET_NAME}}.elf

Environment:
  JLINK_DEVICE     J-Link device name, default: {jlink_device}
  JLINK_IF         Target interface, default: {target_if}
  JLINK_SPEED      Target speed, default: {speed}
  JLINK_PROBE_SN   Optional J-Link probe serial
EOF
}}

if [[ $# -ne 1 ]]; then
    usage >&2
    exit 2
fi

case "$1" in
    -d|--debug)
        BUILD_DIR="${{ROOT_DIR}}/build-debug"
        BUILD_CMD="./build.sh -d"
        ;;
    -r|--release)
        BUILD_DIR="${{ROOT_DIR}}/build-release"
        BUILD_CMD="./build.sh -r"
        ;;
    -h|--help)
        usage
        exit 0
        ;;
    *)
        usage >&2
        exit 2
        ;;
esac

ELF="${{BUILD_DIR}}/${{TARGET_NAME}}.elf"

if [[ ! -f "${{ELF}}" ]]; then
    echo "ELF not found: ${{ELF}}" >&2
    echo "Build first: ${{BUILD_CMD}}" >&2
    exit 1
fi

JLINK_ARGS=(
    -device "${{JLINK_DEVICE}}"
    -if "${{JLINK_IF}}"
    -speed "${{JLINK_SPEED}}"
    -autoconnect 1
    -nogui 1
)

if [[ -n "${{JLINK_PROBE_SN}}" ]]; then
    JLINK_ARGS=(-USB "${{JLINK_PROBE_SN}}" "${{JLINK_ARGS[@]}}")
fi

echo "Using J-Link device: ${{JLINK_DEVICE}}"
JLinkExe "${{JLINK_ARGS[@]}}" <<JLINK_CMDS
loadfile ${{ELF}}
r
g
exit
JLINK_CMDS
"""


def existing_search_paths(root: Path, extra_paths: list[str]) -> list[str]:
    paths = ["$(ProjectDir)/.."]
    for rel in DEFAULT_SEARCH_DIRS:
        if (root / rel).exists():
            paths.append(f"$(ProjectDir)/../{rel}")
    for path in extra_paths:
        if os.path.isabs(path):
            paths.append(path)
        else:
            paths.append(f"$(ProjectDir)/../{path}")

    unique = []
    seen = set()
    for path in paths:
        if path not in seen:
            unique.append(path)
            seen.add(path)
    return unique


def render_jdebug(
    root: Path,
    target_name: str,
    jlink_device: str,
    probe_sn: str,
    flash_addr: str,
    svd: str,
    target_if: str,
    ozone_speed: str,
    search_paths: list[str],
) -> str:
    search_lines = "\n".join(f'  Project.AddSearchPath("{path}");' for path in search_paths)
    project_root = str(root.resolve())
    return f"""/*********************************************************************
* {target_name} Debug project for SEGGER Ozone
*
* Purpose:
*   Open Debug symbols and download the Debug image linked at {flash_addr}.
*********************************************************************/

void OnProjectLoad(void) {{
  Project.AddPathSubstitute("{project_root}", "$(ProjectDir)/..");
  Project.SetDevice("{jlink_device}");
  Project.SetHostIF("USB", "{probe_sn}");
  Project.SetTargetIF("{target_if}");
  Project.SetTIFSpeed("{ozone_speed}");
  Project.AddSvdFile("{svd}");

  Project.AddRootPath("$(ProjectDir)/..");
{search_lines}

  File.Open("$(ProjectDir)/../build-debug/{target_name}.elf");
  Edit.SysVar(VAR_HSS_SPEED, BP_STATE_OFF);
  Edit.SysVar(VAR_BREAK_AT_THIS_SYMBOL, "main");
  Edit.SysVar(VAR_STARTUP_COMPLETION_POINT, "main");
}}

void TargetDownload(void) {{
  Target.LoadMemory("$(ProjectDir)/../build-debug/{target_name}.bin", {flash_addr});
}}

void AfterTargetReset(void) {{
  _SetupTargetFromVector({flash_addr});
}}

void AfterTargetDownload(void) {{
  _SetupTargetFromVector({flash_addr});
}}

void _SetupTargetFromVector(unsigned int VectorTableAddr) {{
  unsigned int SP;
  unsigned int PC;

  SP = Target.ReadU32(VectorTableAddr);
  if (SP != 0xFFFFFFFF) {{
    Target.SetReg("SP", SP);
  }}

  PC = Target.ReadU32(VectorTableAddr + 4);
  if (PC != 0xFFFFFFFF) {{
    Target.SetReg("PC", PC);
  }} else {{
    Util.Error("Project script error: failed to set up PC from vector table", 1);
  }}
}}
"""


def update_gitignore(root: Path) -> None:
    path = root / ".gitignore"
    existing = read_text(path)
    lines = existing.splitlines()
    changed = False
    for entry in ("build/", "build-*/"):
        if entry not in lines:
            lines.append(entry)
            changed = True
    if changed:
        path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).expanduser().resolve()
    if not root.exists():
        raise SystemExit(f"Project root does not exist: {root}")

    target_name = args.target_name or infer_target_name(root)
    if not target_name:
        raise SystemExit("Could not infer target name from CMakeLists.txt; pass --target-name")

    toolchain_file = infer_toolchain_file(root, args.toolchain_file)
    jdebug_name = args.jdebug_name or f"{target_name}_debug.jdebug"
    if not jdebug_name.endswith(".jdebug"):
        jdebug_name += ".jdebug"

    write_file(
        root / "build.sh",
        render_build_sh(target_name, toolchain_file, args.cmake_generator),
        overwrite=args.overwrite,
        executable=True,
    )
    write_file(
        root / "flash.sh",
        render_flash_sh(target_name, args.jlink_device, args.probe_sn, args.target_if, args.jlink_speed),
        overwrite=args.overwrite,
        executable=True,
    )
    write_file(
        root / args.jdebug_dir / jdebug_name,
        render_jdebug(
            root=root,
            target_name=target_name,
            jlink_device=args.jlink_device,
            probe_sn=args.probe_sn,
            flash_addr=args.flash_addr,
            svd=args.svd,
            target_if=args.target_if,
            ozone_speed=args.ozone_speed,
            search_paths=existing_search_paths(root, args.search_path),
        ),
        overwrite=args.overwrite,
    )
    if not args.no_gitignore:
        update_gitignore(root)

    print(f"Generated MCU helper files in {root}")
    print(f"  build.sh")
    print(f"  flash.sh")
    print(f"  {args.jdebug_dir}/{jdebug_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
