#!/usr/bin/env python3
"""The workflow template must be able to reach every script it runs.

It once downloaded one script on its own; that script imports a neighbour, so the job failed
before any model call. Scripts are taken as a whole folder, and every one named must exist.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "serpette-run" / "scripts"
text = (ROOT / "templates" / "serpette.yml").read_text()
problems = [f"fetches a single file: {url}" for url in re.findall(r"\S*raw\.githubusercontent\.com\S*", text)]
named = sorted(set(re.findall(r"([\w-]+\.py)\b", text)))
problems += [f"runs {name}, which is not in {SCRIPTS.relative_to(ROOT)}" for name in named if not (SCRIPTS / name).exists()]
if "skills/serpette-run/scripts" not in text:
    problems.append("does not take the scripts from skills/serpette-run/scripts")
for needed in ("run_state.py\" restore", "run_state.py\" save", "GH_TOKEN"):
    if needed not in text:
        problems.append(f"lacks `{needed}`: day two on GitHub needs saved state and the gh CLI signed in")
print("\n".join(f"templates/serpette.yml {p}" for p in problems) or f"{len(named)} scripts named, all reachable")
sys.exit(1 if problems else 0)
