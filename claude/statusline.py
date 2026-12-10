#!/usr/bin/python3
"""Render Claude Code session data as a compact, two-row status bar."""

import json
import math
import os
import subprocess
import sys
import unicodedata
from pathlib import Path


MODEL = "model"
DISPLAY_NAME = "display_name"
EFFORT = "effort"
LEVEL = "level"
WORKSPACE = "workspace"
CURRENT_DIR = "current_dir"
CWD = "cwd"
REPO = "repo"
NAME = "name"
CONTEXT_WINDOW = "context_window"
USED_PERCENTAGE = "used_percentage"
COST = "cost"
TOTAL_COST_USD = "total_cost_usd"
RATE_LIMITS = "rate_limits"
FIVE_HOUR = "five_hour"
SEVEN_DAY = "seven_day"
SPEND_LIMIT = "spend_limit"
COLUMNS = "COLUMNS"
NO_COLOR = "NO_COLOR"
TERM = "TERM"
DUMB_TERMINAL = "dumb"

RESET = "\033[0m"
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
DIM = "\033[2m"
SEPARATOR = " | "
BRANCH_HEADER = "## "
UNBORN_PREFIXES = ("No commits yet on ", "Initial commit on ")
DETACHED_PREFIX = "HEAD ("
GIT_TIMEOUT_SECONDS = 0.75
WARNING_PERCENT = 70
CRITICAL_PERCENT = 90
BAR_LENGTH = 10
TERMINAL_MARGIN = 4


def field(data, *keys):
    for key in keys:
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def clean(value):
    if not isinstance(value, str):
        return ""
    return "".join(char for char in value if not unicodedata.category(char).startswith("C")).strip()


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if math.isfinite(value) and value >= 0 else None


def cell_width(value):
    return sum(
        0 if unicodedata.combining(char) else 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
        for char in value
    )


def truncate(value, width):
    if width <= 0:
        return ""
    if cell_width(value) <= width:
        return value
    result = ""
    for char in value:
        if cell_width(result + char) > width - 1:
            break
        result += char
    return result + "…"


def git_state(directory):
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", directory,
             "status", "--porcelain=v1", "--branch", "--untracked-files=normal"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=GIT_TIMEOUT_SECONDS, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "", False
    lines = result.stdout.splitlines()
    if result.returncode or not lines or not lines[0].startswith(BRANCH_HEADER):
        return "", False
    branch = lines[0][len(BRANCH_HEADER):]
    for prefix in UNBORN_PREFIXES:
        if branch.startswith(prefix):
            branch = branch[len(prefix):]
            break
    if branch.startswith(DETACHED_PREFIX):
        branch = "detached"
    else:
        branch = branch.split("...", 1)[0]
    return clean(branch), len(lines) > 1


def usage_color(percent):
    if percent is None:
        return DIM
    if percent >= CRITICAL_PERCENT:
        return RED
    if percent >= WARNING_PERCENT:
        return YELLOW
    return GREEN


def render(parts, color):
    return SEPARATOR.join(
        style + text + RESET if color and style else text
        for text, style in parts if text
    )


def parts_width(parts):
    return cell_width(SEPARATOR.join(text for text, _ in parts if text))


def repo_label(repo, branch, dirty, width):
    suffix = " *" if dirty else ""
    available = max(0, width - cell_width(suffix))
    label = repo + (" · " + branch if branch else "")
    if cell_width(label) > available and branch:
        repo_width = min(cell_width(repo), max(0, available // 3))
        if repo_width >= 3 and available - repo_width - 3 >= 3:
            label = truncate(repo, repo_width) + " · " + truncate(branch, available - repo_width - 3)
        else:
            label = truncate(branch, available)
    else:
        label = truncate(label, available)
    return truncate(label + suffix, width)


def identity_row(data, width, color):
    model = clean(field(data, MODEL, DISPLAY_NAME)) or "Claude"
    effort = clean(field(data, EFFORT, LEVEL))
    directory = clean(field(data, WORKSPACE, CURRENT_DIR)) or clean(field(data, CWD)) or os.getcwd()
    repo = clean(field(data, WORKSPACE, REPO, NAME)) or Path(directory).name or directory
    branch, dirty = git_state(directory)
    left = model + (" · " + effort + " effort" if effort else "")
    right = repo_label(repo, branch, dirty, width)
    if cell_width(left + SEPARATOR + right) > width:
        left = model
    if width < 12:
        return render([(truncate(left, width), CYAN)], color)
    left = truncate(left, max(5, width // 3))
    right = repo_label(repo, branch, dirty, width - cell_width(left) - len(SEPARATOR))
    return render([(left, CYAN), (right, YELLOW if dirty else "")], color)


def usage_row(data, width, color):
    percent = number(field(data, CONTEXT_WINDOW, USED_PERCENTAGE))
    percent_text = "—" if percent is None else f"{percent:.0f}%"
    context = "Context " + percent_text
    if percent is not None:
        filled = min(BAR_LENGTH, int(percent * BAR_LENGTH / 100))
        bar = "█" * filled + "░" * (BAR_LENGTH - filled)
        context = f"Context {bar} {percent_text}"
    parts = [(context, usage_color(percent))]
    cost = number(field(data, COST, TOTAL_COST_USD))
    if cost is not None:
        parts.append((f"Est. ${cost:.2f}", DIM))
    for key, label in ((FIVE_HOUR, "5h"), (SEVEN_DAY, "Week"), (SPEND_LIMIT, "Limit")):
        used = number(field(data, RATE_LIMITS, key, USED_PERCENTAGE))
        if used is not None:
            parts.append((f"{label} {used:.0f}%", usage_color(used)))
    if parts_width(parts) > width:
        parts[0] = ("Context " + percent_text, usage_color(percent))
    if parts_width(parts) > width:
        parts[0] = ("Ctx " + percent_text, usage_color(percent))
        parts = [(text.replace("Est. $", "~$").replace("Week ", "Wk "), style) for text, style in parts]
    while len(parts) > 1 and parts_width(parts) > width:
        parts.pop()
    parts[0] = (truncate(parts[0][0], width), parts[0][1])
    return render(parts, color)


def main():
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        data = {}
    try:
        width = max(1, int(os.environ.get(COLUMNS, "100")) - TERMINAL_MARGIN)
    except ValueError:
        width = 100 - TERMINAL_MARGIN
    color = NO_COLOR not in os.environ and os.environ.get(TERM) != DUMB_TERMINAL
    print(identity_row(data, width, color))
    print(usage_row(data, width, color))


if __name__ == "__main__":
    main()
