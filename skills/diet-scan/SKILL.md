---
name: diet-scan
description: Collects cheap, objective signals of code bloat in a repository (duplication, dead code, hotspots, temporal coupling, doc drift) without judging them. Use as the first phase of a diet-code run or whenever someone wants a quick bloat scan of a codebase.
---

# diet-scan

Gather signals. Do not decide what is a problem yet; that is triage's job. Keeping detection separate from judgement keeps this phase cheap and its output reproducible.

## Scope

- Incremental run: the files in `.diet-code/changed_files.txt`, compared against the codebase index so new code that repeats old code is still caught.
- Full run: the whole repository.

## Signals to collect

Prefer existing tools and scripts over reading code yourself.

| Signal | What it means | How |
| --- | --- | --- |
| Duplication | The same knowledge in two places | `python ../../scripts/build_index.py --query` (add `--all` on a full run): exact, near and same-name matches against the whole codebase. A duplicate detector such as jscpd adds block-level matches |
| Dead code | Never called, never run | Unused-export tools for the language (e.g. knip, vulture) |
| Unused dependencies | Installed, never imported | `python ../../scripts/unused_deps.py` |
| Hotspots | Complex and frequently changed | git log churn x size/complexity (Tornhill) |
| Temporal coupling | Files that always change together | git log co-change analysis |
| Competing patterns | Two ways of doing one thing | Compare against `.diet-code/patterns.md` |
| Doc drift | Docs describe code that changed or no longer exists | Compare doc references to current symbols |

Load `../../references/lenses/cross-boundary.md` on every run: duplication between parts of the system (front end and back end, code and SQL) is the most common kind and no single-stack tool sees it. Then pick the lens in `../../references/lenses/` that matches the repo (front end, back end, data) for stack-specific signals.

If a tool is not installed, try running it without installing (`npx --yes <tool>`, `pipx run <tool>`). If that fails, fall back to search, and add a `tooling` signal naming the tool so the reader knows that evidence is weaker.

## Output

A JSON list written to `.diet-code/signals.json`: each item has `kind`, `locations`, `evidence` (raw tool output or numbers) and `source` (which tool). No opinions, no fixes.

Work through the table row by row, then through each lens, and write something for every one: the signals found, or one record with empty `locations` and `evidence: "checked, none found"`. Sort the list by `kind`, then by first location. A fixed checklist and a fixed order are what make two scans of the same code come out the same.
