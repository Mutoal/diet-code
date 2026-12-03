#!/usr/bin/env python3
"""Decide the run type for a diet-code pass without any model call.

Run from the root of the target repository. Prints one of: skip, incremental, full
and writes the list of changed files to .diet-code/changed_files.txt.
After a finished run, call it again with --record incremental|full.

Reads .diet-code/state.json (created if missing) and .diet-code/config.yaml (optional).
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

STATE_DIR = Path(".diet-code")
STATE = STATE_DIR / "state.json"
CONFIG = STATE_DIR / "config.yaml"

DEFAULTS = {"change_threshold_lines": 200, "full_run_every_days": 30}


def load_config():
    cfg = dict(DEFAULTS)
    if CONFIG.exists():
        # Minimal "key: value" parsing to avoid a YAML dependency for top-level ints.
        for line in CONFIG.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if ":" in line and not line.startswith("-"):
                key, val = (p.strip() for p in line.split(":", 1))
                if key in cfg and val.isdigit():
                    cfg[key] = int(val)
    return cfg


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="force a full run")
    parser.add_argument("--record", choices=["incremental", "full"],
                        help="after a finished run: save it to state so the next run starts from here")
    args = parser.parse_args()

    cfg = load_config()
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    head = git("rev-parse", "HEAD").strip()
    today = dt.date.today()

    if args.record:
        state.update(last_run_commit=head, last_run_date=today.isoformat(), last_run_type=args.record)
        state.pop("carried_over", None)
        if args.record == "full":
            state["last_full_run_date"] = today.isoformat()
        STATE_DIR.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(state, indent=2) + "\n")
        print(f"recorded {args.record} run at {head[:7]}")
        return

    last_commit = state.get("last_run_commit")
    last_full = state.get("last_full_run_date")
    full_due = (
        args.full
        or not last_commit
        or not last_full
        or (today - dt.date.fromisoformat(last_full)).days >= cfg["full_run_every_days"]
    )

    STATE_DIR.mkdir(exist_ok=True)
    if full_due:
        Path(STATE_DIR / "changed_files.txt").write_text("")
        print("full")
        return

    numstat = git("diff", "--numstat", f"{last_commit}..{head}")
    changed, total = [], 0
    for row in numstat.splitlines():
        added, deleted, path = row.split("\t", 2)
        if added == "-":  # binary
            continue
        changed.append(path)
        total += int(added) + int(deleted)

    (STATE_DIR / "changed_files.txt").write_text("\n".join(changed))
    if total < cfg["change_threshold_lines"]:
        # Carry over: do not move last_run_commit, so changes accumulate until the threshold.
        state["carried_over"] = {"lines": total, "checked": today.isoformat()}
        STATE.write_text(json.dumps(state, indent=2) + "\n")
        print("skip")
    else:
        print("incremental")
    print(f"changed_lines={total} files={len(changed)}", file=sys.stderr)


if __name__ == "__main__":
    main()
