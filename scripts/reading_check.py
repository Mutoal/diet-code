#!/usr/bin/env python3
"""Compare the reading pass against what can be checked without a model.

  reading_check.py [READING.json]    default .diet-code/reading.json; run from the target repository root

The reading pass is the one part of the scan a model does, so it is the part that can
quietly get worse: on a larger codebase, or on a cheaper model. This prints three counts
that need no judgement:

  unresolved   places whose file does not exist or whose line is past the end of the file
  uncovered    mechanical leads (files in different parts that change together, duplicated
               code in two files) that no answer lists two files of
  bare         questions whose answers list no place at all

Exit status is 1 when anything is unresolved or uncovered, so a run can stop and say so.
A lead can be uncovered for a good reason (the files change together and share no rule),
so `uncovered` is a prompt to read those files again, not proof of a miss.
"""
import json
import re
import sys
from pathlib import Path

SIGNALS = Path(".diet-code/signals.json")


def path_of(place):
    return re.sub(r":\d+.*$| .*$", "", str(place))


def main():
    reading = Path(sys.argv[1] if len(sys.argv) > 1 else ".diet-code/reading.json")
    answers = json.loads(reading.read_text())
    signals = json.loads(SIGNALS.read_text())

    unresolved = []
    for answer in answers:
        for place in answer.get("places", []):
            path, line = Path(path_of(place)), re.search(r":(\d+)", str(place))
            if not path.is_file():
                unresolved.append(place)
            elif line and int(line.group(1)) > len(path.read_text(errors="ignore").splitlines()):
                unresolved.append(place)

    covered = [{path_of(p) for p in a.get("places", [])} for a in answers]
    uncovered = []
    for s in signals:
        files = {path_of(l) for l in s.get("locations", [])}
        lead = (s["kind"] == "duplication" and len(files) > 1) or \
               (s["kind"] == "temporal-coupling" and "different parts" in s.get("evidence", ""))
        if lead and not any(len(files & places) > 1 for places in covered):
            uncovered.append({"id": s.get("id"), "kind": s["kind"], "files": sorted(files)})

    asked = {a.get("question") for a in answers}
    bare = sorted(q for q in asked if not any(a.get("places") for a in answers if a.get("question") == q))

    print(json.dumps({"answers": len(answers), "places": sum(len(a.get("places", [])) for a in answers),
                      "unresolved": unresolved, "uncovered": uncovered, "bare": bare}, indent=1))
    sys.exit(1 if unresolved or uncovered else 0)


if __name__ == "__main__":
    main()
