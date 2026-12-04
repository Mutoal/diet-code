# diet-code for agents

This repository contains skills for reducing code bloat. If your agent does not load `SKILL.md` skills natively, use this file as the entry point.

## Entry point

To run a maintenance pass on a repository, read and follow `skills/diet-run/SKILL.md`. It decides which other skills to run and in what order.

## Skills

| Skill | Path | Purpose |
| --- | --- | --- |
| diet-run | skills/diet-run/SKILL.md | Orchestrator: picks run type, dispatches phases, keeps state |
| diet-scan | skills/diet-scan/SKILL.md | Reading pass: knowledge defined in more than one place (after `scripts/scan.py`) |
| diet-triage | skills/diet-triage/SKILL.md | Turn signals into ranked, named hypotheses |
| diet-investigate | skills/diet-investigate/SKILL.md | Confirm or reject a hypothesis |
| diet-plan | skills/diet-plan/SKILL.md | Plan safe steps (Mikado graph) |
| diet-specify | skills/diet-specify/SKILL.md | Write spec, acceptance criteria, issues |
| diet-execute | skills/diet-execute/SKILL.md | Implement in small reversible steps |
| diet-verify | skills/diet-verify/SKILL.md | Independently check the goal was met |
| diet-docs-sync | skills/diet-docs-sync/SKILL.md | Keep docs and names consistent with code |

Shared material lives in `references/` (vocabulary, domain lenses, platform commands) and `scripts/` (deterministic checks).

`scripts/fast_lane.py` picks the removals that need no investigation; the rules are in `references/fast-lane.md`.

Run each phase in a fresh session or sub-agent, with only the inputs listed in `skills/diet-run/SKILL.md`. `agents/` holds ready-made sub-agent definitions for Claude Code; they also document which tools each phase should have. The session that verifies a change must not be the one that made it.

## Rules every phase follows

- Prefer deletion. The best change removes code and keeps behaviour.
- Do not remove anything until you know why it exists.
- Never edit the acceptance criteria or frozen tests of the task you are implementing.
- Report numbers from `scripts/`, not from your own estimate.
- If verification fails or tests are already failing, stop making changes and report it.
