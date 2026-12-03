---
name: diet-run
description: Orchestrates a diet-code maintenance pass that finds and removes code bloat (duplication, dead code, competing patterns, doc drift) left by AI agent coding. Use when asked to run diet-code, do a daily or scheduled cleanup, reduce codebase size, cut technical debt, or check a repo for bloat, even if the skill is not named.
---

# diet-run

You coordinate one maintenance pass. You decide whether to run at all, which kind of run it is, and which phases to dispatch. You do not do the phases' work yourself.

## Why this exists

Software that is used keeps growing in complexity unless someone works to reduce it (Lehman). Agents speed that up because each session starts without the team's accumulated understanding (Naur: the program's "theory" lives in people's heads, and agents leave after every session). This pass is the small, continuous improvement (kaizen) that pushes back, and the place where that theory gets written down.

## 1. Decide the run type (no model judgement needed)

Run `python ../../scripts/change_budget.py` (path relative to this skill) from the target repo root. It reads `.diet-code/state.json` and `.diet-code/config.yaml` and prints one of:

- `skip`: changes since the last run are under the threshold. Record "carried over" in state and stop. This costs nothing, which is the point.
- `incremental`: run the pipeline on the changed files only.
- `full`: first run, a full run is due, or the user asked for one.

Respect a user's explicit request for a full run over the script's answer.

## 2. Load memory

Before dispatching anything, read what earlier sessions left so you do not start from zero:

- Open issues with `diet-code` labels on the tracker: the findings ledger (see `../../references/platforms/`).
- `docs/decisions/` (architecture decision records) if present.
- `.diet-code/patterns.md`: the canonical way this repo does things.

## 3. Dispatch phases as separate sub-agents

Run each phase as its own sub-agent with only the context it needs. Separation is what makes the result trustworthy: nobody grades their own work.

1. `diet-scan` -> signals
2. `diet-triage` -> ranked hypotheses (cap: `max_deep_dives` from config)
3. `diet-investigate` per hypothesis -> confirmed or rejected
4. For each confirmed: `diet-plan` -> `diet-specify` -> `diet-execute` -> `diet-verify`
5. `diet-docs-sync` on whatever changed

Use the model tier in config for each phase: cheap models for scan and triage, strongest for plan and verify.

## 4. Update state and memory

Write the run's commit, date, run type and cost to `.diet-code/state.json`. Make sure rejected hypotheses are recorded (closed issue with reason) so the next run does not re-flag them.

## Output

A short summary: run type, findings opened, PRs opened, net production lines removed (from `../../scripts/net_lines.py`), and anything carried over.
