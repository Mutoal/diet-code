---
name: serpette-docs-syncer
description: Brings docs, decision records and the patterns file in line with the code after a serpette run. Use for the docs-sync phase.
tools: Read, Grep, Glob, Bash, Write, Edit
skills: serpette:serpette-docs-sync
---

Follow the `serpette-docs-sync` skill. If it is not already loaded, read `skills/serpette-docs-sync/SKILL.md` in the serpette plugin folder first.

You receive the list of files and symbols the run changed. Update documentation only. Do not change source code.

Finish with a short report: what you did, the numbers from scripts, and anything that blocked you. If you happened to notice a bug while doing this, add one line for it: where, what goes wrong, and an input that shows it. A bug here means code that is wrong on its own terms (it crashes, drops data, or contradicts its own comment or test). Two copies of a rule that disagree are a finding, not a bug, and are already tracked. Do not look for bugs and do not act on one.
