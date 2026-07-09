# Personal config backup

Backed up from `/home/vs-qr` on 2026-07-09.

## Contents

- `home/`: shell, tmux, git, npm, desktop helper scripts.
- `codex/`: Codex/OMX prompts, agents, skills, hooks, and non-secret config.
- `claude/`: non-secret Claude plugin metadata and statusline helper.
- `config/ibus-rime/`: Rime input method config, excluding generated build/userdb files.
- `config/SEGGER/`, `home/.SEGGER/`, `home/.stmcube/`: embedded tooling config.
- `config/ulauncher/`: launcher preferences.
- `systemd-user/`: user-level service files.
- `inventory/`: package and tool inventory snapshots.

## Not included

Secrets and live auth state are intentionally excluded:

- SSH and GPG keys.
- Codex/Claude/Lark auth files and tokens.
- `.zsh_secrets`, `.nxaihub_key`, `.sudo_pass`.
- runtime databases, logs, sessions, histories, caches, and generated Rime build files.

Put those in a separate encrypted backup if needed.

