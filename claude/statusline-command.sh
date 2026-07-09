#!/bin/sh
# Claude Code statusLine — Powerline style (compact)
# Requires a Nerd Font / Powerline-patched font

input=$(cat)

# full path for git; shortened for display
cwd_full=$(echo "$input" | jq -r '.workspace.current_dir // .cwd // empty')
cwd=$(echo "$cwd_full" | sed "s|$HOME|~|" | sed 's|.*/\([^/]*/[^/]*\)$|\1|')
model=$(echo "$input" | jq -r '.model.display_name // empty' \
        | sed 's/Claude //' | sed 's/ [0-9].*//')
used=$(echo "$input" | jq -r '.context_window.used_percentage // empty')

SEP=""      # U+E0B0  solid right arrow
SEP_THIN="" # U+E0B1  thin right arrow

branch=$(git -C "${cwd_full:-$(pwd)}" rev-parse --abbrev-ref HEAD 2>/dev/null)

# ── Seg 1: path  (green BG) ──────────────────────────────────────────────────
printf '\033[1;30m\033[42m %s ' "${cwd:-$(basename "$(pwd)")}"

# ── Seg 2: branch  (purple BG) ───────────────────────────────────────────────
if [ -n "$branch" ]; then
  printf '\033[00m\033[32m\033[45m%s\033[1;97m  %s ' "$SEP" "$branch"
fi

# ── Seg 3: ctx%  (dark-gray BG) ──────────────────────────────────────────────
if [ -n "$used" ]; then
  if [ -n "$branch" ]; then
    printf '\033[00m\033[35m\033[100m%s' "$SEP"
  else
    printf '\033[00m\033[32m\033[100m%s' "$SEP"
  fi
  pct=$(printf '%.0f' "$used")
  if   [ "$pct" -ge 80 ]; then printf '\033[1;91m'
  elif [ "$pct" -ge 50 ]; then printf '\033[1;93m'
  else                          printf '\033[1;92m'
  fi
  printf ' %s%% ' "$pct"
fi

# ── Seg 4: model  (dark-gray BG) ─────────────────────────────────────────────
if [ -n "$model" ]; then
  if [ -n "$used" ]; then
    printf '\033[37m%s' "$SEP_THIN"
  elif [ -n "$branch" ]; then
    printf '\033[00m\033[35m\033[100m%s' "$SEP"
  else
    printf '\033[00m\033[32m\033[100m%s' "$SEP"
  fi
  printf '\033[1;97m %s ' "$model"
fi

# ── Final arrow ────────────────────────────────────────────────────────────────
if [ -n "$used" ] || [ -n "$model" ]; then
  printf '\033[00m\033[90m%s' "$SEP"
fi

printf '\033[00m'
