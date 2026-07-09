---
name: mcu-project-scripts
description: "Generate standard MCU firmware project helper files: build.sh for Debug/Release CMake builds, flash.sh for J-Link flashing, and SEGGER Ozone .jdebug debug projects. Use when creating or updating embedded C/C++ MCU projects that need build/flash/debug scripts, J-Link/GD-Link compatible flashing flows, or Ozone debug configuration."
---

# MCU Project Scripts

## Overview

Use this skill to add repeatable build, flash, and Ozone debug files to MCU firmware projects, especially CMake + arm-none-eabi projects using SEGGER J-Link/Ozone.

The bundled generator writes:

- `build.sh`: `-d/--debug` builds into `build-debug/`, `-r/--release` builds into `build-release/`
- `flash.sh`: `-d/--debug` and `-r/--release` flash the matching ELF with `JLinkExe`
- `jdebug/<target>_debug.jdebug`: Ozone project that opens Debug ELF and downloads Debug BIN
- `.gitignore` entries for `build/` and `build-*/`

## Workflow

1. Inspect the project first:
   - Read `CMakeLists.txt` for target name, toolchain file, linker flash base, and output naming.
   - Read existing README/scripts for J-Link device names and preferred SWD speed.
   - For Ozone, identify CPU SVD (`Cortex-M4F.svd`, `Cortex-M23.svd`, etc.), flash base address, and optional J-Link probe serial.

2. Prefer the bundled generator:

   ```sh
   python3 ~/.codex/skills/mcu-project-scripts/scripts/generate_mcu_project_files.py \
     --project-root . \
     --jlink-device GD32F425RE \
     --probe-sn 240710115 \
     --svd '$(InstallDir)/Config/CPU/Cortex-M4F.svd' \
     --flash-addr 0x08000000 \
     --overwrite
   ```

   Add `--target-name <name>` if the target cannot be inferred from CMake. Add repeated `--search-path <path>` entries for vendor libraries outside the project root.

3. Review generated files before building:
   - Confirm `TARGET_NAME` matches the produced ELF/BIN/HEX basename.
   - Confirm `JLINK_DEVICE` matches the SEGGER device database or the local J-Link config.
   - Confirm Ozone uses `$(ProjectDir)/..` paths because the `.jdebug` file lives under `jdebug/`.

4. Validate:
   - Run `bash -n build.sh flash.sh`.
   - Run `./build.sh -d` and `./build.sh -r`.
   - Run `./flash.sh -h`; do not actually flash hardware unless the user asked.
   - Check that `jdebug/<target>_debug.jdebug` opens `../build-debug/<target>.elf` and downloads `../build-debug/<target>.bin`.

## Defaults

- Build directories: `build-debug/`, `build-release/`
- CMake generator: `Unix Makefiles`
- Toolchain file: infer `cmake/arm-none-eabi.cmake` if present
- Flash address: `0x08000000`
- J-Link interface: `SWD`
- J-Link speed: `4000`
- Ozone speed: `4 MHz`
- Ozone host interface: `USB`

## Guardrails

- Keep generated scripts executable.
- Do not commit build outputs.
- Do not overwrite existing project-specific scripts unless `--overwrite` is intentional.
- Preserve user changes in dirty worktrees; stage only relevant generated files when committing.
- If a project already has a flash helper, either keep it and make `flash.sh` delegate to it, or replace only with explicit user intent.
