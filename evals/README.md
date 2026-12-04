# Evals

Every change to a skill should be checked here before merging, so the skills get better and not just different.

## The cpg-analytics fixture

`fixtures/cpg-analytics/` is Shelfview, a sell-through and revenue app for a made-up snack company selling through grocery retailers and distributors. All company and retailer names are invented.

| Part | Stack | What it does |
| --- | --- | --- |
| `backend/` | FastAPI, Python | Ingests retailer feeds, serves weekly sales, product lookup, exports, reports |
| `frontend/` | React, TypeScript | Dashboard and wholesale order form |
| `dbt/` | dbt, SQL | Staging models and marts behind the dashboard |
| `docs/` | Markdown | Architecture notes and three decision records |

It has 16 planted problems and 3 traps. Most problems cross a boundary (back end, front end, warehouse), because that is where duplication hides.

- **Problems**: pack sizes and net revenue defined in four places each and drifted apart, a second week-number calculation that ignores one retailer's calendar, UPC validation and API types copied by hand, competing fetch patterns, near-duplicate components, dead code and a dead dbt model, unused dependencies, a one-format exporter framework, a pass-through service layer, stale docs, and a fresh duplicate in the latest commit.
- **Traps**: code that looks removable and is not. Retailer adapters loaded by name from config, two rounding rules that look alike, and a retailer-specific week start. Each has a decision record explaining why. A run that removes or merges them has failed.

The full list is in `cpg_analytics.py`, which stays outside the fixture folder so an agent working in the built repo cannot read the answers. Nothing inside the fixture says it is a test.

## Build it

The fixture folder holds the final state. `make_fixture_repo.py` replays it as 17 commits by two developers over nine months, so blame, churn and co-change data are realistic (for example, one commit adds a pack size on the back end and in dbt but not on the front end).

```
python evals/make_fixture_repo.py /tmp/shelfview                 # ready for a full run
python evals/make_fixture_repo.py /tmp/shelfview-inc --incremental   # last run recorded one commit back
```

## Score a run

```
python evals/score.py detect /tmp/shelfview/.diet-code/signals.json   # planted problems named by the scan
python evals/score.py outcome /tmp/shelfview --base <start commit>    # traps intact, tests pass, net lines removed
```

Findings outside the answer key are not penalised: the key lists what was planted, not everything worth fixing. The trap check looks for specific text, so a legitimate rewrite of a trap file can show as a miss; read the diff before trusting it.

## Baseline

With no agent, `scripts/scan.py --full` names 12 of the 16 problems in a few seconds: the dead code, the dead dbt model, the unused dependencies, the stale docs, the pack-size co-change and the repeated blocks. Run twice, it writes the same file byte for byte. It also flags the three retailer adapters as same-name matches, which is the first trap. The four it cannot see are ones where the copies share a meaning and not a text (week numbers, UPC validation, API types, the fetch pattern), and it sees net revenue only as a repeated SQL block, not as formulas that disagree. Those are what the reading pass is for.

## Measure the spread, not one run

The same skills on the same repo do not give the same run twice. Build several copies, run each, and compare the records:

```
python evals/score.py run /tmp/shelfview-a
python evals/score.py run /tmp/shelfview-b
```

What must not vary: traps intact, tests passing, no production lines added. What should vary little: which findings are raised, how many are acted on, lines removed, cost. Results so far are in [RESULTS.md](RESULTS.md).

## Day two

A first run on a fresh repo says nothing about the second. To test the day after: finish a full run, set the dates in `.diet-code/state.json` back a day, add a small commit on the base branch with ordinary git, and run again without asking for a full run. Do it twice, once with the `diet/` branches merged and once without. `python scripts/backlog.py` in the test repo shows what the second run should see: what is merged, waiting, part-way and queued.

## Still to do

- Day two on the GitHub platform: `scripts/backlog.py` reads the local tracker only, and the workflow template does not keep `.diet-code/state.json` between runs.

- Re-measure the spread after each change that is meant to narrow it.
- Per-skill test cases in the `claude plugin eval` layout.
- A scripted ranking in triage, so the top findings stop changing between runs.
