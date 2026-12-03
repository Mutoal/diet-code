---
name: diet-run
description: Orchestrates a diet-code maintenance pass that finds and removes code bloat (duplication, dead code, competing patterns, doc drift) left by AI agent coding. Use when asked to run diet-code, do a daily or scheduled cleanup, reduce codebase size, cut technical debt, or check a repo for bloat, even if the skill is not named.
---

# diet-run

You coordinate one maintenance pass. You decide whether to run at all, which kind of run it is, and which phases to dispatch. You do not do the phases' work yourself.

Script paths below are relative to this skill's folder. Run them from the target repo root.

## Why this exists

Software that is used keeps growing in complexity unless someone works to reduce it (Lehman). Agents speed that up because each session starts without the team's accumulated understanding (Naur: the program's "theory" lives in people's heads, and agents leave after every session). This pass is the small, continuous improvement (kaizen) that pushes back, and the place where that theory gets written down.

## 1. Decide the run type (no model judgement needed)

Run `python ../../scripts/change_budget.py`. It reads `.diet-code/state.json` and `.diet-code/config.yaml` and prints one of:

- `skip`: changes since the last run are under the threshold. The script records them as carried over. Stop here. This costs nothing, which is the point.
- `incremental`: run the pipeline on the changed files only.
- `full`: first run, a full run is due, or the user asked for one (`--full`).

## 2. Load memory

Read what earlier sessions left so you do not start from zero:

- Issues with `diet:` labels on the tracker, open and closed: the findings ledger (see `../../references/platforms/`).
- `docs/decisions/` (architecture decision records) if present.
- `.diet-code/patterns.md`: the canonical way this repo does things.

## 3. Stop the line if something is already broken (jidoka)

Do not start new execute work when any of these is true. Scan, triage and investigate may still run, since they change nothing.

- An issue is labelled `diet:blocked` and still open.
- The test suite fails on the base branch before you touch anything.

Say so at the top of your summary. A defect passed downstream costs more than a paused run, and a refactor on top of failing tests cannot be verified.

## 4. Update the index

Run `python ../../scripts/build_index.py`. It re-parses only files whose content changed, so the scan can compare new code against the whole codebase cheaply.

## 5. Dispatch phases as separate sub-agents

Separation is what makes the result trustworthy: nobody grades their own work. Give each agent only the inputs listed, and pass the model for its phase from config. If config sets no models, use the cheapest tier for scan, triage and docs-sync, the middle tier for investigate, specify and execute, and the strongest for plan and verify.

| Phase | Agent | Receives |
| --- | --- | --- |
| diet-scan | diet-scanner | run type, changed files |
| diet-triage | diet-triager | signals file, findings ledger |
| diet-investigate | diet-investigator | one hypothesis issue (cap: `max_deep_dives`) |
| diet-plan | diet-planner | one confirmed issue |
| diet-specify | diet-specifier | one planned issue |
| diet-execute | diet-implementer | one specified issue |
| diet-verify | diet-verifier | issue number and PR number only |
| diet-docs-sync | diet-docs-syncer | files and symbols the run changed |

In Claude Code these agents ship with the plugin, each limited to the tools its phase needs. In other tools, start a fresh session per phase with the same inputs. The verifier must never share a session with the implementer.

A finding labelled `diet:needs-human` gets a plan and stops there: do not specify or execute it. Its fix changes behaviour, and that is a person's call. List these first in your summary, with what would change.

Investigations may run in parallel. Everything from plan onward runs one finding at a time, because those phases switch branches in a shared working folder.

If verification fails: label the issue `diet:blocked`, stop dispatching execute work for the rest of this run, and report it. Do not ask the implementer to argue with the verifier.

## 6. Record cost after each phase

`python ../../scripts/log_cost.py add --run <date> --phase <phase> --model <model> --tokens <n> --seconds <s>` using the usage the sub-agent reported. Cost per net line removed is the number that tells the user whether a run was worth it.

## 7. Record the run

`python ../../scripts/change_budget.py --record incremental|full`. Make sure rejected hypotheses are closed with their reason so the next run does not re-flag them.

## Output

A short summary: run type, findings opened, PRs opened, anything blocked or carried over, net production lines removed (`../../scripts/net_lines.py`) and cost (`../../scripts/log_cost.py summary --run <date> --net-lines <n>`).
