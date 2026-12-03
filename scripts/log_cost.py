#!/usr/bin/env python3
"""Record what each phase of a run cost, and summarise cost per net line removed.

Run from the root of the target repository. Records go to .diet-code/cost_log.jsonl.

  log_cost.py add --run 2026-12-03 --phase scan --model haiku --tokens 18000 [--seconds 40] [--usd 0.02]
  log_cost.py summary [--run 2026-12-03] [--net-lines 120]

Token counts come from the sub-agent's usage report. --usd is optional; without it
the summary reports tokens only.
"""
import argparse
import datetime as dt
import json
from collections import defaultdict
from pathlib import Path

LOG = Path(".diet-code/cost_log.jsonl")


def add(args):
    LOG.parent.mkdir(exist_ok=True)
    record = {
        "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "run": args.run, "phase": args.phase, "model": args.model,
        "tokens": args.tokens, "seconds": args.seconds, "usd": args.usd,
    }
    with LOG.open("a") as handle:
        handle.write(json.dumps(record) + "\n")


def summary(args):
    rows = [json.loads(line) for line in LOG.read_text().splitlines() if line.strip()] if LOG.exists() else []
    if args.run:
        rows = [r for r in rows if r["run"] == args.run]
    phases = defaultdict(lambda: {"tokens": 0, "seconds": 0, "usd": 0.0, "calls": 0})
    for r in rows:
        p = phases[r["phase"]]
        p["tokens"] += r["tokens"] or 0
        p["seconds"] += r["seconds"] or 0
        p["usd"] += r["usd"] or 0.0
        p["calls"] += 1
    total = {key: sum(p[key] for p in phases.values()) for key in ("tokens", "seconds", "usd", "calls")}
    result = {"runs": sorted({r["run"] for r in rows}), "by_phase": dict(phases), "total": total}
    if args.net_lines is not None:
        result["net_production_lines_removed"] = args.net_lines
        if args.net_lines > 0:
            result["tokens_per_net_line"] = round(total["tokens"] / args.net_lines)
            if total["usd"]:
                result["usd_per_net_line"] = round(total["usd"] / args.net_lines, 4)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add")
    a.add_argument("--run", required=True, help="run id, e.g. the date")
    a.add_argument("--phase", required=True)
    a.add_argument("--model", default="")
    a.add_argument("--tokens", type=int, required=True)
    a.add_argument("--seconds", type=float, default=0)
    a.add_argument("--usd", type=float, default=None)
    a.set_defaults(func=add)
    s = sub.add_parser("summary")
    s.add_argument("--run")
    s.add_argument("--net-lines", type=int)
    s.set_defaults(func=summary)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
