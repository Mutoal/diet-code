#!/usr/bin/env python3
"""Print the plan for a run: settings and the ordered phases with agent and model.

The orchestrator follows this output instead of working the order, models and
limits out for itself, so two runs with the same config are set up the same way.
Run from the root of the target repository. With --run-type backlog the scan and
triage phases are left out: a backlog run works on findings earlier runs already made.
"""
import argparse
import json
from pathlib import Path

from serpette_config import load_config

PHASES = [
    ("scan", "serpette-scanner", "once, after scripts/scan.py has run: the reading pass"),
    ("fast-lane specify", "serpette-specifier", "once per group printed by scripts/fast_lane.py: open its issue"),
    ("fast-lane execute", "serpette-implementer", "straight after that group's specify"),
    ("fast-lane verify", "serpette-verifier", "a fresh agent; finish one group before starting the next, and all groups before triage"),
    ("triage", "serpette-triager", "once"),
    ("investigate", "serpette-investigator", "once per hypothesis; these may run in parallel"),
    ("plan", "serpette-planner", "once per confirmed finding and once per finding that questions.py status marks replan, one at a time"),
    ("specify", "serpette-specifier", "once per planned issue that is not labelled serpette:needs-human"),
    ("execute", "serpette-implementer", "once per specified issue"),
    ("verify", "serpette-verifier", "once per pull request, always a fresh agent"),
    ("docs-sync", "serpette-docs-syncer", "once, last, on every run that got past triage or worked the backlog"),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-type", choices=["backlog", "incremental", "full"], default="full")
    backlog = parser.parse_args().run_type == "backlog"
    config = load_config()
    lane = "off" if str(config["fast_lane"]).lower() in ("off", "false", "no", "0") else "on"
    print(json.dumps({
        "scripts": str(Path(__file__).resolve().parent),
        "platform": config["platform"],
        "max_deep_dives": config["quiet_day_backlog"] if backlog else config["max_deep_dives"],
        "dead_code_min_age_days": config["dead_code_min_age_days"],
        "fast_lane": lane,
        "fast_lane_max_lines": config["fast_lane_max_lines"],
        "lenses": config["lenses"],
        "phases": [{"phase": phase, "agent": agent, "model": config["models"].get(phase.replace(" ", "-"), config["models"].get(phase.split()[-1], "sonnet")),
                    "when": when}
                   for phase, agent, when in PHASES
                   if (lane == "on" or not phase.startswith("fast-lane"))
                   # a backlog run has no fresh scan, so nothing that depends on one
                   and not (backlog and (phase in ("scan", "triage") or phase.startswith("fast-lane")))],
    }, indent=2))


if __name__ == "__main__":
    main()
