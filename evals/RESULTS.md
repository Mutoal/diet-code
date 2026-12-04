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
