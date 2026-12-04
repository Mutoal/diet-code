#!/usr/bin/env python3
"""Net production lines removed between two git refs.

Tests, docs and generated files are reported separately and never counted toward
the production number. Run from the root of the target repository.

Usage: net_lines.py BASE [HEAD]
"""
import fnmatch
import json
import subprocess
import sys

NON_PRODUCTION = [
    "*test*", "*spec*", "*__tests__*", "*fixtures*",
    "*.md", "*.mdx", "*.rst", "*.txt", "docs/*",
    "*.lock", "*lock.json", "*.min.*", "*generated*", "*/dist/*", "*/build/*",
    ".diet-code/*",
]


def is_production(path: str) -> bool:
    lowered = path.lower()
    return not any(fnmatch.fnmatch(lowered, pat) for pat in NON_PRODUCTION)


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    base = sys.argv[1]
    head = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    out = subprocess.run(
        ["git", "diff", "--numstat", f"{base}...{head}"],
        check=True, capture_output=True, text=True,
    ).stdout

    totals = {"production": [0, 0], "other": [0, 0]}
    for row in out.splitlines():
        added, deleted, path = row.split("\t", 2)
        if added == "-":
            continue
        bucket = "production" if is_production(path) else "other"
        totals[bucket][0] += int(added)
        totals[bucket][1] += int(deleted)

    prod_added, prod_deleted = totals["production"]
    result = {
        "net_production_lines_removed": prod_deleted - prod_added,
        "production": {"added": prod_added, "deleted": prod_deleted},
        "tests_docs_generated": {"added": totals["other"][0], "deleted": totals["other"][1]},
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
