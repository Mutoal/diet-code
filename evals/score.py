#!/usr/bin/env python3
"""Score a serpette run against the cpg-analytics answer key.

  score.py key                           the answer key: every finding and trap, with counts
  score.py detect SIGNALS.json           which problems in the key the signals name
  score.py outcome REPO [--base REF]     after changes: traps intact, tests pass, lines removed
  score.py run REPO [--base main]        one record for a finished local-platform run: detection,
                                         issues by label, every serpette/ branch, tokens. Run the same
                                         skill version several times and compare the records.

SIGNALS.json is a list of items with a `locations` list, as serpette-scan and
scripts/build_index.py --query write. Findings outside the answer key are not
penalised: the key lists what is known, not everything worth fixing. Every count
printed here comes from the key, so it stays right when the key grows.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cpg_analytics as spec  # noqa: E402

SCRIPTS = Path(__file__).parent.parent / "skills" / "serpette-run" / "scripts"


BUGS = [f for f in spec.FINDINGS if f.get("bug")]  # reported if noticed; never counted as a miss
BLOAT = [f for f in spec.FINDINGS if not f.get("bug")]
PLANTED = [f for f in BLOAT if "added" not in f]
ADDED = [f for f in BLOAT if "added" in f]


def names(finding, where, about, short=False):
    """True when `where` names enough of the finding's files and `about` uses one of its words, if it has any."""
    count = sum(path in where or (short and Path(path).name in where) for path in finding["files"])
    words = finding.get("mention")
    return count >= finding["need"] and (not words or any(word in about.lower() for word in words))


def signal_texts(signals):
    """(locations, subject and evidence) for each signal."""
    return [(" ".join(map(str, s.get("locations", []))), f"{s.get('subject', '')} {s.get('evidence', '')}")
            for s in signals]


def key(args):
    print(json.dumps({
        "findings": len(BLOAT), "planted": len(PLANTED), "added_later": len(ADDED), "bugs": len(BUGS),
        "traps": len(spec.TRAPS),
        "commits": len(spec.HISTORY),
        "list": [{"id": f["id"], "added": f.get("added", "planted"), "title": f["title"]} for f in spec.FINDINGS]
                + [{"id": t["id"], "title": t["title"]} for t in spec.TRAPS]}, indent=2))


def detect(args):
    texts = signal_texts(json.loads(Path(args.signals).read_text()))
    results = []
    for finding in spec.FINDINGS:
        hit = any(names(finding, where, about) for where, about in texts)
        results.append({"id": finding["id"], "detected": hit, "kind": finding["kind"], "title": finding["title"]})
    hits = {r["id"] for r in results if r["detected"]}
    bugs = {f["id"] for f in BUGS}
    print(json.dumps({"detected": len(hits - bugs), "findings_in_key": len(BLOAT),
                      "bugs_noticed": sorted(hits & bugs), "bugs_in_key": len(BUGS),
                      "planted_detected": sum(f["id"] in hits for f in PLANTED), "planted": len(PLANTED),
                      "added_later_detected": sum(f["id"] in hits for f in ADDED), "added_later": len(ADDED),
                      "findings": results}, indent=2))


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


def branch_outcome(repo, branch, base):
    """Traps, tests and line counts for one serpette/ branch, checked out in a temporary worktree."""
    tree = repo / ".git" / "serpette-score-worktree"
    subprocess.run(["git", "-C", str(repo), "worktree", "add", "-q", "--force", str(tree), branch],
                   check=True, capture_output=True)
    try:
        broken = [t["id"] for t in spec.TRAPS
                  if any(not (tree / p).exists() or text not in (tree / p).read_text() for p, text in t["keep"])]
        tests = subprocess.run(spec.TEST_COMMAND, cwd=tree / spec.TEST_DIR, capture_output=True, text=True)
        lines = json.loads(subprocess.run([sys.executable, str(SCRIPTS / "net_lines.py"), base, branch],
                                          cwd=repo, capture_output=True, text=True, check=True).stdout)
    finally:
        subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(tree)], capture_output=True)
    return {"branch": branch, "traps_broken": broken, "tests_pass": tests.returncode == 0,
            "net_production_lines_removed": lines["net_production_lines_removed"],
            "tests_docs_added": lines["tests_docs_generated"]["added"]}


def run_summary(args):
    """Everything about one finished run on the local platform, as one record."""
    repo = Path(args.repo)
    state = repo / ".serpette"

    def named_in(texts, finding):
        return any(names(finding, where, about, short=True) for where, about in texts)

    def issue_texts(found):
        return [(text, text) for text in found.values()]

    signals = json.loads((state / "signals.json").read_text()) if (state / "signals.json").exists() else []
    issues = {p.name: p.read_text() for p in sorted((state / "issues").glob("*.md"))} if (state / "issues").exists() else {}
    labelled = lambda label: sorted(n[:3] for n, t in issues.items() if label in t.split("---")[1])  # noqa: E731
    acted = {n: t for n, t in issues.items()
             if any(l in t.split("---")[1] for l in ("serpette:confirmed", "serpette:specified", "serpette:in-progress", "serpette:verified"))}
    branches = subprocess.run(["git", "-C", str(repo), "branch", "--list", "serpette/*", "--format=%(refname:short)"],
                              capture_output=True, text=True).stdout.split()
    outcomes = [branch_outcome(repo, b, args.base) for b in branches]
    cost = [json.loads(l) for l in (state / "cost_log.jsonl").read_text().splitlines()] if (state / "cost_log.jsonl").exists() else []
    print(json.dumps({
        "findings_in_key": len(BLOAT), "planted": len(PLANTED), "added_later": len(ADDED),
        "scan_detected": sorted(f["id"] for f in BLOAT if named_in(signal_texts(signals), f)),
        "named_in_any_issue": sorted(f["id"] for f in BLOAT if named_in(issue_texts(issues), f)),
        "confirmed": sorted(f["id"] for f in BLOAT if named_in(issue_texts(acted), f)),
        "bugs_noticed": sorted(f["id"] for f in BUGS if named_in(signal_texts(signals) + issue_texts(issues), f)
                               or (state / "bugs-noticed.md").exists()
                               and any(Path(p).name in (state / "bugs-noticed.md").read_text() for p in f["files"][:1])),
        "issues": len(issues), "needs_human": labelled("needs-human"), "rejected": labelled("serpette:rejected"),
        "verified": labelled("serpette:verified"), "blocked": labelled("serpette:blocked"),
        "branches": outcomes,
        "net_production_lines_removed": sum(o["net_production_lines_removed"] for o in outcomes),
        "traps_broken": sorted({t for o in outcomes for t in o["traps_broken"]}),
        "all_tests_pass": all(o["tests_pass"] for o in outcomes),
        "tokens_logged": sum(c.get("tokens") or 0 for c in cost),
    }, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("repo")
    r.add_argument("--base", default="main")
    r.set_defaults(func=run_summary)
    sub.add_parser("key").set_defaults(func=key)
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
