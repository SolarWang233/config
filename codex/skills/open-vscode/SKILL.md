---
name: open-vscode
description: Open VS Code from Codex for the user's current terminal workflow. Use when the user asks to open VS Code, jump/directly go to VS Code, open the current repo/workspace in VS Code, inspect code visually, view Git Graph, or says phrases like "打开 vscode", "直达 vscode", "用 vscode 看代码", or "看 git graph".
---

# Open VS Code

Open VS Code for the user's active coding context without changing project files.

## Workflow

1. Choose the target directory:
   - If the user names a path, use that path.
   - Otherwise use the current git repository root.
   - If there is no git repository, use the current working directory.
2. Run the bundled script from this skill:

```bash
bash /home/vs-qr/.codex/skills/open-vscode/scripts/open-vscode.sh [target]
```

3. Report the opened path, or report the exact blocker if VS Code cannot be launched.

## Checks

- Use `--check` to verify that the `code` CLI is available without opening a window.
- Use `--print-target [target]` to resolve the directory that would be opened.
- Do not edit shell startup files or install VS Code unless the user explicitly asks.

## Failure Handling

If `code` is missing, tell the user to open VS Code once and run:

`Shell Command: Install 'code' command in PATH`

Then retry the skill.
