#!/usr/bin/env python3
"""Print the plan for a run: settings and the ordered phases with agent and model.

The orchestrator follows this output instead of working the order, models and
limits out for itself, so two runs with the same config are set up the same way.
Run from the root of the target repository.
"""
import json

from diet_config import load_config

PHASES = [
    ("scan", "diet-scanner", "once, after scripts/scan.py has run: the reading pass"),
    ("triage", "diet-triager", "once"),
    ("investigate", "diet-investigator", "once per hypothesis; these may run in parallel"),
    ("plan", "diet-planner", "once per confirmed finding and once per finding that questions.py status marks replan, one at a time"),
    ("specify", "diet-specifier", "once per planned issue that is not labelled diet:needs-human"),
    ("execute", "diet-implementer", "once per specified issue"),
    ("verify", "diet-verifier", "once per pull request, always a fresh agent"),
    ("docs-sync", "diet-docs-syncer", "once, last, on every run that got past triage"),
]


def main():
    config = load_config()
    print(json.dumps({
        "platform": config["platform"],
        "max_deep_dives": config["max_deep_dives"],
        "dead_code_min_age_days": config["dead_code_min_age_days"],
        "lenses": config["lenses"],
        "phases": [{"phase": phase, "agent": agent, "model": config["models"].get(phase, "sonnet"), "when": when}
                   for phase, agent, when in PHASES],
    }, indent=2))


if __name__ == "__main__":
    main()
