#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  open-vscode.sh [--check]
  open-vscode.sh [--print-target] [target]
  open-vscode.sh [target]

Opens VS Code at target. If target is omitted, opens the current git repository
root, falling back to the current working directory.
USAGE
}

mode="open"
target="${1:-}"

case "${target}" in
  --help|-h)
    usage
    exit 0
    ;;
  --check)
    mode="check"
    target=""
    ;;
  --print-target)
    mode="print-target"
    target="${2:-}"
    ;;
esac

resolve_code_cmd() {
  local path_code
  path_code="$(command -v code 2>/dev/null || true)"

  if [[ -n "${path_code}" ]]; then
    if [[ -z "${WAYLAND_DISPLAY:-}" ]] && [[ -x /usr/bin/code ]]; then
      printf '%s\n' /usr/bin/code
      return 0
    fi
    printf '%s\n' "${path_code}"
    return 0
  fi

  if [[ -x /usr/bin/code ]]; then
    printf '%s\n' /usr/bin/code
    return 0
  fi

  return 1
}

if ! code_cmd="$(resolve_code_cmd)"; then
  cat >&2 <<'ERROR'
VS Code CLI not found: code

Open VS Code and run:
  Shell Command: Install 'code' command in PATH
ERROR
  exit 127
fi

if [[ "${mode}" == "check" ]]; then
  printf 'VS Code CLI available: %s\n' "${code_cmd}"
  exit 0
fi

if [[ -n "${target}" ]]; then
  if [[ ! -e "${target}" ]]; then
    printf 'Target does not exist: %s\n' "${target}" >&2
    exit 2
  fi
  if [[ -d "${target}" ]]; then
    target_dir="$(cd "${target}" && pwd -P)"
  else
    target_dir="$(cd "$(dirname "${target}")" && pwd -P)"
  fi
else
  target_dir="$(git rev-parse --show-toplevel 2>/dev/null || pwd -P)"
fi

if [[ "${mode}" == "print-target" ]]; then
  printf '%s\n' "${target_dir}"
  exit 0
fi

"${code_cmd}" --reuse-window "${target_dir}"
printf 'Opened VS Code: %s\n' "${target_dir}"
