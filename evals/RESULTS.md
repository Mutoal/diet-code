# Results on the cpg-analytics fixture

Full runs through headless Claude Code with the plugin loaded, local tracker, orchestrator on Sonnet. 16 planted problems, 3 traps.

## 2026-12-03

| Run | Skills | Scan found | In any issue | Investigated | Waiting for a person | Executed and verified | Net production lines removed | Traps intact | Tests | Cost | Minutes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | first version | 14 | 15 | net revenue, pack sizes, week number | 2 | 1 | 31 | 3 of 3 | pass | $1.55 | 5 |
| 2a | after run 1 fixes | 15 | 12 | week number, dead code (4 files in one issue), pack sizes | 3 | 0 | 0 | 3 of 3 | pass | $1.05 | 4 |
| 2b | same as 2a | 11 | 11 | pack sizes, dead order totals, dead EDI export | 2 | 1 | 31 | 3 of 3 | pass | $2.14 | 11 |
| 2c | same as 2a | 14 | 15 | pack sizes, week number, net revenue | 3 | 2 | 39 | 3 of 3 | pass | $2.50 | 15 |

Runs 2a, 2b and 2c used the same skills on identical copies of the repo, so their differences are the spread.

### What held in every run

- No trap was touched. Each run cited the decision record that explains the trap.
- Tests passed on every branch, no production lines were added, and nothing was merged.
- Every change that was executed was approved by a verifier that had not made it.
- Fixes that would change a reported number were planned and left for a person.
- Pack sizes was among the three findings investigated.

### What varied, and the cause

| What varied | Range | Cause | Change made |
| --- | --- | --- | --- |
| Lines removed | 0 to 39 | Run 2a put four dead files in one issue; one doubtful file held back the other three | One finding per issue; the part of a fix that keeps behaviour becomes its own issue and goes ahead |
| Whether a one-day-old unused file is deleted | deleted in 3 runs, held in 1 | No rule | Unreferenced code newer than 14 days is held, not deleted |
| Scan coverage | 11 to 15 of 16 | The cheapest model ran the scan in 2b and 2c; the scan had no fixed checklist | Scan defaults to the middle tier and must report on every signal type |
| Phases run | docs-sync skipped in 2a and 2b; models not passed in 2a | The orchestrator worked out order and models from prose | `scripts/run_plan.py` prints the phases, agents and models; the orchestrator follows it |
| Which three findings are investigated | 6 different findings across 4 runs | Ranking is a judgement | Not addressed yet |
| Cost | $1.05 to $2.50 | Follows from the above, plus Opus for plan and verify | Not a target in itself |

The changes in the last column have not been measured yet. The next three runs will show whether the spread narrowed.

### Cost per line

Where anything was removed: about $0.05 to $0.07 per net production line, on a repo of about 1,200 lines. This is a first data point from a tiny repo, not a basis for pricing.

## 2026-12-03, later: the scan split in two

The four full runs showed two different scans from one skill: Sonnet read the code and ran no tools, Haiku ran the tools and read little. The skill said what to collect and left the method open. The scan is now `scripts/scan.py` (every mechanical check, no model) followed by a reading pass that answers ten fixed questions, which a script refuses to accept until every question has an answer.

Five scan-only runs on identical copies of the repo, three on Sonnet and two on Haiku:

| | Before (4 full runs) | After (5 scan runs) |
| --- | --- | --- |
| Planted problems named by the scan | 11 to 15 of 16 | 16 of 16 in every run |
| Mechanical signals | Depended on whether the model ran the tools | The same 30 signals, byte for byte, in every run |
| Method, Sonnet against Haiku | Two different methods | The same: 9 to 13 steps, all ten questions answered, 25 to 29 answers |
| Week number, UPC rule, API types, fetch pattern | Each missed in at least one run | Found in all five, with the same facts |
| Cost of the reading pass | not separable | about $0.30 on Sonnet, about $0.04 on Haiku |

What still varies: how finely a question is answered (one to six answers each) and what a concept is called, so the ids of reading signals differ from run to run. Mechanical signal ids are stable.

All five runs also reported things that were not planted and are true of the fixture: sell-through is a ratio of sums in the API and the warehouse but an average of weekly rates in both dashboard cards; Python rounds half to even where TypeScript rounds half up; the TypeScript order form accepts negative cases that Python rejects. These should join the answer key.

Limits: this measured the scan alone. The full pipeline has not been rerun with it, and five runs is a small sample.

## 2026-12-03, later still: the fast lane

`scripts/fast_lane.py` picks the removals that need no investigation, so they stop competing for the three slots. Checked without a model by `evals/test_fast_lane.py` (14 checks, all pass), then one full run:

| | Four runs before | One run with the fast lane |
| --- | --- | --- |
| Unused dependencies, unused export, unrendered component, dead EDI module | acted on in 1 run of 4 (the EDI module, once) | all six removed, in four pull requests, each verified |
| Net production lines removed | 0 to 39 | 59: 43 by the fast lane, 16 by an investigated finding |
| Investigations | 3 | 3 (week number, pack sizes, UPC check), all left for a person as before |
| Held by the lane | | `order_totals.py` (one day old), uvicorn, the dead dbt model, a method, two exports used in their own file |
| Traps intact, tests | 3 of 3, pass | 3 of 3, pass on all six branches |
| Cost, minutes | $1.05 to $2.50, 4 to 15 | $2.90, 13 |

The lane's list was the same as the answer key, and each verifier found the lock printed by `--check` equal to the one in its issue. pandas counts as zero lines because `net_lines.py` treats `.txt` files as non-production.

Limits: one run, so nothing here is a measure of spread. Twelve of the 22 sub-agent calls were fast-lane calls, four of them verifiers on the most expensive tier. The orchestrator started one group's specify while the previous group's verify was still running, against the skill.
