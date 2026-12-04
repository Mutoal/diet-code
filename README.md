# serpette

Agent skills that prune your codebase.

A serpette is the small curved knife used to prune vines: many small, precise cuts, repeated every season, so the plant puts its energy where it matters.

AI coding agents add code far more readily than they delete it. Each session starts from scratch, so agents re-implement helpers that already exist, introduce a second way of doing something, and leave dead code behind. Across a team using different agents, this compounds fast. A bigger, less consistent codebase then makes every future agent session slower and less accurate.

serpette is a set of skills that runs on a schedule (daily is the default) and works the other way: it finds bloat, proves it, plans the removal, does it in small safe steps, and checks the result with an agent that did not do the work.

> Status: early. The pipeline runs end to end on a test repo (see `evals/RESULTS.md`); it has not been run on a production codebase yet.

## How it works

```
serpette-run (orchestrator)
  -> scan.py           every mechanical check, no model, same result every run
  -> serpette-scan         reading pass: the same knowledge defined in several places
  -> fast_lane.py      removals a script can prove safe go straight to specify, execute, verify
  -> serpette-triage       signals become named hypotheses, ranked by value
  -> serpette-investigate  confirm or reject each hypothesis (Chesterton's fence)
  -> serpette-plan         Mikado graph of safe steps, characterisation tests first
  -> serpette-specify      spec + acceptance criteria -> issue + sub-issues (locked)
  -> serpette-execute      small reversible steps, net production lines removed
  -> serpette-verify       independent check against the original goal
  -> serpette-docs-sync    docs and names match the code
```

Each phase runs as a separate sub-agent (defined in `agents/`) with only the tools it needs. The goal and acceptance criteria are written before implementation and the implementer cannot change them. The verifier sees the goal and the diff, has no editing tools, and a failed verification stops further changes until it is cleared. Metrics come from scripts, not from an agent's own report: net production lines removed, duplicates found, and cost per phase.

### Keeping it cheap

- **Full run**: first run, on demand, and periodically (monthly by default) to catch slow drift.
- **Incremental run**: only code changed since the last run, checked against a cached index of the whole codebase so new duplicates of old code are still caught.
- **Change budget**: small changes carry over to the next day until they cross a threshold. Below it, the run stops before any model call.
- **Backlog**: each run investigates a few findings and queues the rest in a ledger. Later runs take from the queue before finding anything new to do. Whether a quiet day also works the queue is a setting (`quiet_day_backlog`, off by default).

Scripts make the cheap decisions; the model is used for judgement.

## Install

### Claude Code

```
claude plugin marketplace add Mutoal/serpette
claude plugin install serpette@serpette
```

### Codex

```
codex plugin marketplace add Mutoal/serpette
```

Then install Serpette from the plugins directory.

### Cursor and other agents

The repository follows the open Agent Plugins layout (`plugin.json` and `skills/<name>/SKILL.md`). Add it as a plugin from its Git URL, install the skills with `npx skills add Mutoal/serpette`, or point your agent at [AGENTS.md](AGENTS.md).

Only the Claude Code route has been tested so far. The sub-agent definitions in `agents/` are Claude Code's; other hosts run the same skills and need a fresh session per phase, as AGENTS.md explains.

## Configure

Copy `templates/config.yaml` to `.serpette/config.yaml` in your repo and adjust thresholds, full-run frequency and the model used for each phase. For a scheduled run on GitHub, copy `templates/serpette.yml` to `.github/workflows/`; with Claude Code, a scheduled task that runs `serpette-run` works too.

## Example: a CPG analytics stack

`evals/fixtures/cpg-analytics` is a small sell-through and revenue app for a made-up snack company: a FastAPI service that ingests retailer feeds, a React dashboard, and dbt marts. It is the kind of system Mutoal builds for consumer packaged goods companies, and it carries the bloat such systems collect: pack sizes defined in four places, net revenue computed four slightly different ways, dead exports and models, and a few things that look removable and are not.

```
python evals/make_fixture_repo.py /tmp/shelfview    # builds it as a git repo with 17 commits of history
```

Then run `serpette-run` there. See [evals/README.md](evals/README.md) for scoring.

## Works alongside

serpette is a maintenance crew, not a build-time assistant. It pairs well with interactive skills you use while building (for example Matt Pocock's skills): those keep quality high at the source; serpette cleans up what slips through.

## Foundations

The vocabulary and method come from Fowler, Feathers, Beck, Ousterhout, Tornhill, the Mikado Method, Brooks, Parnas, Lehman, Naur, and from other engineering fields: lean manufacturing, value engineering, design for assembly and axiomatic design. See [references/glossary.md](skills/serpette-run/references/glossary.md) and [references/sources.md](skills/serpette-run/references/sources.md).

## License

MIT
