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

## 2026-12-03, later still: which model runs the reading pass

Seventeen more scan-only runs on identical copies of the repo (14 on Haiku, 3 on Sonnet), added to the five above: 16 Haiku runs against 6 Sonnet runs. Every run finished, merged its answers and named 16 of 16 planted problems, so the count cannot separate the models. The comparison below is on what could differ.

| | Sonnet (6 runs) | Haiku (16 runs) |
| --- | --- | --- |
| Planted problems named | 16 of 16 in every run | 16 of 16 in every run |
| Six meaning-level problems (pack sizes, net revenue, week number, UPC rule, API types, fetch pattern): every expected file listed | 36 of 36 answers | 96 of 96 answers |
| `agree` wrong on one of those six | 0 runs | 3 runs (API types marked as agreeing, while the evidence says the client type lacks `week` and `returns`) |
| Evidence gives a concrete input (week number, UPC rule, pack sizes, net revenue) | 24 of 24 | 62 of 64 (two net revenue answers name no figures) |
| Evidence that is muddled or places a fact wrongly | 3 answers (the Northmart figure attributed to the distributor card, which only shows Lakehead) | 5 answers ("three ways" followed by two, four times; one comparison of one case against two) |
| Places that do not resolve (line past the end of the file) | 0 of 756 places | 5 of 1,858 places, in 4 runs |
| Answers per run | 18 to 31 | 11 to 49 |
| Reading signals added per run | 18 to 31 | 11 to 38 |
| First merge attempt failed | 4 runs (script run from the skill folder, so it could not find `signals.json`; second attempt worked) | 0 runs |
| Merge refused for a missing question | 0 runs | 0 runs |
| Tool calls | 6 to 10 | 11 to 17 |
| Seconds | 62 to 82 | 77 to 214 |
| Cost | $0.30 to $0.35 | $0.025 to $0.17, median $0.03 |

Every numeric claim checked against the fixture source was true for both models (week 1 against week 2 for Valuco on 2026-01-03, 5925 against 6135 for Lakehead, 3849.5 against 3895 for Northmart, the 13-digit code 4006381333931, 0.8068 against 0.8056 for sell-through).

### The tail

- Worst Sonnet run: the first merge crashed and was retried, and one true figure was attributed to the wrong card. Nothing was mislabelled.
- Worst Haiku run: API types recorded as `knowledge-duplicate` when it should be `knowledge-drift`, plus one place pointing past the end of a file. Nothing was missed. The wrong label matters because later phases treat drift and duplication differently.
- The out-of-range lines came from numbering several files in one `cat -n`, which counts across files.

### Decision: the default stays on Sonnet

Haiku did not miss anything in 16 runs, at a tenth of the cost. That is not enough to change the default:

- Where the models differed, Haiku had the wider spread: answers per run, wrong `agree`, lines that do not exist, time. 3 of 16 against 0 of 6 is not a significant difference (it would happen by chance about one time in three), so this is a lean, not a finding.
- With no miss in 16 runs, the miss rate per run could still be as high as 17% (95% bound). With 6 Sonnet runs the bound is 39%. Neither number shows a difference in detection, in either direction.
- The saving is about $0.27 on a run that costs $1 to $2.50. A problem the scan does not record is not found by any later phase.
- The fixture cannot show the case that matters (next section).

A repository about the size of the fixture can set `models.scan: haiku` with little risk. Two changes would make that safer and are worth measuring: say in the skill that a field, case or check present in one copy and absent from another counts as disagreeing, and have the merge refuse places that do not resolve.

### What the test repo cannot tell

The fixture is about 1,200 lines. Both models read the source files in a handful of commands and then answered with the whole codebase in view. At a hundred times the size that is not possible: the reading pass has to choose what to open, working from the leads in `signals.json` and from searches. The result then depends on search and selection, which this fixture never exercised, and on holding ten questions over many more steps. Expect coverage to fall for both models, and more for the cheaper one: the four full runs before the split showed Haiku running tools and reading little when the method was open, and that is the condition a large codebase recreates. There is no measurement of this. It needs a larger fixture, or a real repository with a hand-made key.

### A check that needs no model

`scripts/reading_check.py` compares `reading.json` with what can be verified: places that do not resolve, mechanical leads (files in different parts that change together, code duplicated across two files) that no answer lists two files of, and questions answered with no place. On these 22 runs it flagged the 5 bad places in 4 Haiku runs, and in 4 runs (3 Sonnet, 1 Haiku) a lead that was half covered: the service layer listed without the repository it forwards to. No run missed a concept, so its power to catch a real miss is untested. It is not yet called by the scan; a rising count of uncovered leads from one run to the next would be the sign that the reading pass has started to miss things.

Limits: scan alone, one small fixture, the answer key as it stood before sell-through, rounding and negative cases were added. The comparison of evidence was read by one reviewer, not scored by a script.
