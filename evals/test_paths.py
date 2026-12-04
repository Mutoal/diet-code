#!/usr/bin/env python3
"""Every scripts/ or references/ path a skill or agent names must exist relative to the skill folder.

Skills are installed by copying skill folders, so a path that leaves the skills folder
(or names a file that was moved) works in this repo and breaks for everyone else.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
problems, checked = [], 0
for doc in sorted(ROOT.glob("skills/*/SKILL.md")) + sorted(ROOT.glob("skills/*/references/**/*.md")):
    skill = ROOT / "skills" / doc.relative_to(ROOT / "skills").parts[0]
    for span in re.findall(r"`([^`\n]+)`", doc.read_text()):
        for token in span.split():
            if not re.search(r"(^|/)(scripts|references)/", token) or "<" in token or token.startswith("."):
                if not token.startswith("../"):
                    continue
            if not re.search(r"(scripts|references)/", token):
                continue
            # a path is relative to the skill folder, or to the file itself for links between references
            target = token.rstrip(".,;:)")
            checked += 1
            if not any((base / target).exists() for base in (skill, doc.parent)):
                problems.append(f"{doc.relative_to(ROOT)}: `{target}` does not exist from the skill folder")
            elif ROOT / "skills" not in (skill / target).resolve().parents and not (doc.parent / target).exists():
                problems.append(f"{doc.relative_to(ROOT)}: `{target}` leaves the skills folder")
print("\n".join(problems) or f"{checked} paths checked, all inside the skills folder")
sys.exit(1 if problems else 0)
