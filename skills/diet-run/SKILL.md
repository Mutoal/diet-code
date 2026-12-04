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
- `backlog`: a quiet day too, but earlier findings are waiting and `quiet_day_backlog` allows working some of them. Leave out the scan and triage (step 4 and those two phases) and do the rest.
- `incremental`: run the pipeline on the changed files only.
- `full`: first run, a full run is due, or the user asked for one (`--full`).

## 2. Load memory

Read what earlier sessions left so you do not start from zero:

- Issues with `diet:` labels on the tracker, open and closed: the findings ledger (see `../../references/platforms/`). On the local platform run `python ../../scripts/backlog.py` instead of reading the files: it closes findings whose branch a person has merged and prints what is blocked, waiting for a person, waiting for a merge, part-way, rejected and queued. Yesterday's findings are only memory if every run sorts them the same way.
- `docs/decisions/` (architecture decision records) if present.
- `.diet-code/patterns.md`: the canonical way this repo does things.

## 3. Stop the line if something is already broken (jidoka)

Do not start new execute work when any of these is true. Scan, triage and investigate may still run, since they change nothing.

- An issue is labelled `diet:blocked` and still open.
- The test suite fails on the base branch before you touch anything.

Say so at the top of your summary. A defect passed downstream costs more than a paused run, and a refactor on top of failing tests cannot be verified.

## 4. Run the mechanical scan

Run `python ../../scripts/scan.py`, with `--full` on a full run. It runs every mechanical check in a fixed order (duplicate code, unused code and dependencies, dead dbt models, stale doc references, hotspots, co-change), updates the codebase index, and writes `.diet-code/signals.json`. No model is involved, so this half of the scan is the same on every run and cannot be skipped or done differently.

## 5. Dispatch phases as separate sub-agents

Run `python ../../scripts/run_plan.py --run-type <type>`. It prints the settings and the ordered phases, each with its agent and model. Follow that output exactly: same order, the model it names for each agent, and no phase skipped unless its `when` says so. Docs-sync runs last on every run that got past triage, even when nothing was executed. The plan comes from a script so that two runs with the same config are set up the same way.

On the local platform, once triage has finished (straight away on a backlog run), run `python ../../scripts/backlog.py take --run-type <type>`. Its `work` list is the whole of this run's work from investigate onward: those issues, each starting at the phase it names, plus any issue the planner splits off from one of them, and no others. It fills the run's slots with findings an earlier run left part-way, then this run's new hypotheses, then the ledger queue from the top, which it turns into hypothesis issues itself. A finding that already has a branch waiting for a merge is finished as far as a run is concerned: do not reopen it, redo it or build on its branch. If `work` is empty, say why (the output's `stopped`) and go to docs-sync.

Separation is what makes the result trustworthy: nobody grades their own work. Give each agent only these inputs:

| Phase | Receives |
| --- | --- |
| scan (the reading pass) | run type, changed files |
| triage | signals file, findings ledger |
| investigate | one hypothesis issue |
| plan | one confirmed issue |
| specify | one planned issue |
| execute | one specified issue |
| verify | issue number and PR number only |
| docs-sync | files and symbols the run changed, issues from this run |

In Claude Code the agents ship with the plugin, each limited to the tools its phase needs. In other tools, start a fresh session per phase with the same inputs. The verifier must never share a session with the implementer.

A finding labelled `diet:needs-human` is not specified or executed: its fix changes behaviour, and that is a person's call. The planner splits off any part that keeps behaviour as its own issue without that label, and that issue goes through specify, execute and verify like any other. List the waiting findings first in your summary, with what would change.

Investigations may run in parallel. Everything from plan onward runs one finding at a time, because those phases switch branches in a shared working folder.

If verification fails: label the issue `diet:blocked`, stop dispatching execute work for the rest of this run, and report it. Do not ask the implementer to argue with the verifier.

## 6. Record cost after each phase

`python ../../scripts/log_cost.py add --run <date> --phase <phase> --model <model> --tokens <n> --seconds <s>` using the usage the sub-agent reported. Cost per net line removed is the number that tells the user whether a run was worth it.

## 7. Record the run

`python ../../scripts/change_budget.py --record backlog|incremental|full`. Make sure rejected hypotheses are closed with their reason so the next run does not re-flag them.

## Output

A short summary: run type, findings waiting for a person and branches waiting for a merge (from `backlog.py`), findings opened, PRs opened, anything blocked or carried over, net production lines removed (`../../scripts/net_lines.py`) and cost (`../../scripts/log_cost.py summary --run <date> --net-lines <n>`).
