#!/usr/bin/env python3
"""
scan-chats.py — Extract meaningful user messages from Claude Code session history.

Reads ~/.claude/history.jsonl, filters out noise (commands, greetings, passwords,
pasted terminal output), and outputs clean messages grouped by date.

Usage:
    scan-chats.py --today          # Today's messages
    scan-chats.py --days 3         # Last 3 days
    scan-chats.py --date 2026-04-14
    scan-chats.py --all            # Everything
    scan-chats.py --output out.md  # Write to file instead of stdout
"""

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

CLAUDE_DIR = Path.home() / ".claude"
HISTORY_FILE = CLAUDE_DIR / "history.jsonl"

# Patterns to filter out
NOISE_PATTERNS = [
    re.compile(r"^/"),                      # slash commands
    re.compile(r"^!"),                      # shell escapes
    re.compile(r"^\[Pasted text"),           # pasted content markers
    re.compile(r"^vs-qr@"),                 # pasted terminal output
    re.compile(r"密码|password", re.I),      # passwords
    re.compile(r"^\s*$"),                    # empty
    re.compile(r"^[\w.-]+@[\w.-]+\.\w+$"),  # email addresses alone
    re.compile(r"^https?://\S+$"),          # bare URLs alone
    re.compile(r"^(docker|git|make|sudo|npm|pip)\s", re.I),  # raw commands
]

# Short greetings / noise (matched case-insensitively, <= 10 chars)
TRIVIAL_MESSAGES = {
    "你好", "nihao", "hi", "hello", "hey", "ok", "好的", "嗯", "是的", "对",
    "yes", "no", "sure", "exit", "你看看", "go on", "好", "谢谢", "thanks",
}


def is_noise(msg: str) -> bool:
    text = msg.strip()
    if len(text) <= 10 and text.lower() in TRIVIAL_MESSAGES:
        return True
    for pat in NOISE_PATTERNS:
        if pat.search(text):
            return True
    # Skip messages that look like pasted terminal/log output (multi-line with common markers)
    lines = text.split("\n")
    if len(lines) > 3:
        terminal_markers = sum(1 for l in lines if re.match(r"^[\$#>]|^\w+@\w+:|^(Processing|Setting up|Unpacking|Preparing)", l))
        if terminal_markers >= len(lines) * 0.5:
            return True
    return False


def parse_timestamp(ts) -> datetime:
    if isinstance(ts, (int, float)):
        # Unix timestamp in milliseconds
        return datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
    elif isinstance(ts, str):
        # ISO format
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return datetime.now(tz=timezone.utc)


def load_history(start_date=None, end_date=None):
    """Load and filter messages from history.jsonl."""
    if not HISTORY_FILE.exists():
        print(f"Error: {HISTORY_FILE} not found", file=sys.stderr)
        sys.exit(1)

    messages = []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue

            text = entry.get("display", "")
            if not text:
                continue

            ts = parse_timestamp(entry.get("timestamp", 0))
            date = ts.date()

            # Date range filter
            if start_date and date < start_date:
                continue
            if end_date and date > end_date:
                continue

            # Handle pasted content — extract the actual pasted text
            pasted = entry.get("pastedContents", {})
            if text.startswith("[Pasted text") and pasted:
                # Get the pasted content
                for key, val in pasted.items():
                    if isinstance(val, dict):
                        pasted_text = val.get("content", "")
                        if pasted_text and not is_noise(pasted_text):
                            text = pasted_text
                            break
                else:
                    continue

            if is_noise(text):
                continue

            messages.append({
                "text": text,
                "timestamp": ts,
                "date": date,
                "session_id": entry.get("sessionId", ""),
                "project": entry.get("project", ""),
            })

    return messages


def group_by_date(messages):
    """Group messages by date."""
    groups = {}
    for msg in messages:
        d = msg["date"]
        if d not in groups:
            groups[d] = []
        groups[d].append(msg)
    return dict(sorted(groups.items()))


def format_output(messages):
    """Format messages as markdown for review/processing."""
    grouped = group_by_date(messages)
    lines = []
    lines.append("# Claude Code Chat Messages — English Practice Material\n")
    lines.append(f"Extracted: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"Total messages: {len(messages)}\n")

    for date, msgs in grouped.items():
        lines.append(f"## {date.strftime('%Y-%m-%d (%A)')}\n")
        for i, msg in enumerate(msgs, 1):
            time_str = msg["timestamp"].strftime("%H:%M")
            text = msg["text"].strip()
            # Truncate very long messages (pasted code etc)
            if len(text) > 300:
                text = text[:300] + "..."
            lines.append(f"{i}. **[{time_str}]** {text}")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Extract Claude Code chat messages for English practice")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--today", action="store_true", help="Today's messages only")
    group.add_argument("--days", type=int, metavar="N", help="Last N days")
    group.add_argument("--date", type=str, metavar="YYYY-MM-DD", help="Specific date")
    group.add_argument("--all", action="store_true", help="All messages")
    parser.add_argument("--output", "-o", type=str, metavar="FILE", help="Output file (default: stdout)")

    args = parser.parse_args()

    today = datetime.now(tz=timezone.utc).date()

    if args.today:
        start_date = today
        end_date = today
    elif args.days:
        start_date = today - timedelta(days=args.days - 1)
        end_date = today
    elif args.date:
        try:
            d = datetime.strptime(args.date, "%Y-%m-%d").date()
        except ValueError:
            print(f"Error: invalid date format '{args.date}', use YYYY-MM-DD", file=sys.stderr)
            sys.exit(1)
        start_date = d
        end_date = d
    elif args.all:
        start_date = None
        end_date = None
    else:
        # Default: today
        start_date = today
        end_date = today

    messages = load_history(start_date, end_date)

    if not messages:
        print("No messages found for the specified date range.", file=sys.stderr)
        sys.exit(0)

    output = format_output(messages)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Written {len(messages)} messages to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
