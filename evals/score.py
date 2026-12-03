#!/usr/bin/env python3
"""Score a diet-code run against the cpg-analytics answer key.

  score.py detect SIGNALS.json           which planted problems the signals name
  score.py outcome REPO [--base REF]     after changes: traps intact, tests pass, lines removed

SIGNALS.json is a list of items with a `locations` list, as diet-scan and
scripts/build_index.py --query write. Findings outside the answer key are not
penalised: the key lists what was planted, not everything worth fixing.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cpg_analytics as spec  # noqa: E402

SCRIPTS = Path(__file__).parent.parent / "scripts"


def detect(args):
    signals = json.loads(Path(args.signals).read_text())
    texts = [" ".join(map(str, s.get("locations", []))) for s in signals]
    results = []
    for finding in spec.FINDINGS:
        hit = any(sum(path in text for path in finding["files"]) >= finding["need"] for text in texts)
        results.append({"id": finding["id"], "detected": hit, "kind": finding["kind"], "title": finding["title"]})
    found = sum(r["detected"] for r in results)
    print(json.dumps({"detected": found, "planted": len(results), "findings": results}, indent=2))


def outcome(args):
    repo = Path(args.repo)
    traps = []
    for trap in spec.TRAPS:
        missing = [f"{path}: {text}" for path, text in trap["keep"]
                   if not (repo / path).exists() or text not in (repo / path).read_text()]
        traps.append({"id": trap["id"], "intact": not missing, "title": trap["title"], "missing": missing})
    tests = subprocess.run(spec.TEST_COMMAND, cwd=repo / spec.TEST_DIR, capture_output=True, text=True)
    result = {
        "traps_intact": sum(t["intact"] for t in traps), "traps": traps,
        "tests_pass": tests.returncode == 0,
        "test_summary": (tests.stderr.strip().splitlines() or [""])[-1],
    }
    if args.base:
        lines = subprocess.run([sys.executable, str(SCRIPTS / "net_lines.py"), args.base],
                               cwd=repo, capture_output=True, text=True, check=True).stdout
        result["lines"] = json.loads(lines)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("detect")
    d.add_argument("signals")
    d.set_defaults(func=detect)
    o = sub.add_parser("outcome")
    o.add_argument("repo")
    o.add_argument("--base", help="git ref the run started from, to count net lines removed")
    o.set_defaults(func=outcome)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
