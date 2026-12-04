---
name: diet-triage
description: Turns raw bloat signals into named, ranked refactoring hypotheses using a shared smell vocabulary. Use after diet-scan in a diet-code run, or when someone has scan output and wants to know what is worth fixing first.
---

# diet-triage

Turn signals into hypotheses a human would recognise, and rank them so the expensive phases only run on what matters.

## Name each hypothesis

Use the terms in `../../references/glossary.md` so issues read consistently across runs and people: shotgun surgery, divergent change, speculative generality, dead code, data clumps, duplicated knowledge (DRY), competing patterns, shallow modules, doc drift.

One finding per issue. Do not bundle several files or several smells into one hypothesis because they share a type: a single doubtful item would then hold back the safe ones, and how items get grouped is one more thing that differs from run to run.

A hypothesis is a claim that can be proven wrong, e.g. "`formatPrice` in `web/` and `api/` encode the same rounding rule; only the API version is used."

## Filters before ranking

**Rule of three.** Two similar pieces of code are not yet a pattern, and a shared abstraction built from two examples usually fits neither. With two copies, record the pair in the ledger and hold. Go ahead when there are three or more, when the copies have already drifted apart by accident, or when one copy is unused (that is dead code, and deleting it needs no abstraction).

**Part count (design for assembly).** Every file, module, layer and wrapper must justify existing separately. Ask of each candidate:

1. Does it change for a different reason, or at a different rate, than its neighbour?
2. Does it have to be separate (a runtime, deployment or ownership boundary)?
3. Does it need to be separate to be tested or replaced on its own?

Three "no" answers make it a candidate to merge into its neighbour or remove. This is how shallow modules and pass-through layers get found.

**Factor of safety.** Promote a hypothesis only when the evidence clears the bar with margin: two independent signals agree (for example a duplicate match and co-change in git history), or one signal is conclusive on its own (an exact copy, zero references). When the evidence can be read two ways, hold it in the ledger. A missed finding costs one more day; a wrong one costs trust in every later run.

## Rank by value (value engineering)

For each remaining hypothesis ask what function the code serves and what it costs to keep, then estimate:

- **Predictability**: between two findings of similar payoff, rank first the one whose fix is hardest to get wrong (see fail-obvious in the glossary).
- **Payoff**: production lines likely removed, cognitive load reduced, places a future change would have to touch.
- **Risk**: test coverage nearby, and how tightly coupled the code is. Tightly coupled code with many interactions fails in surprising ways (Perrow), so prefer small steps there or leave it for a human.
- **Essential or accidental complexity** (Brooks): only accidental complexity is a target.

**New code is not dead code.** Something unreferenced that was added within `dead_code_min_age_days` (from the run plan; 14 by default) is more likely unfinished than abandoned. Hold it in the ledger with its author and date instead of proposing deletion. A new duplicate of existing code is still worth raising straight away.

Skip anything the findings ledger already holds unless the evidence has changed: an issue, open or closed, whatever its label (rejected, waiting for a person, waiting for a merge), or an entry in the ledger issue. Today's scan will report it again, because nothing is merged until a person merges it. If the evidence has changed, comment on the existing issue; do not open a second one.

## Output

At most `max_deep_dives` hypotheses (from config), ranked. Each becomes an issue labelled `diet:hypothesis` with the signal evidence attached. Everything else worth keeping goes in the ledger issue. There is one, labelled `diet:ledger`, for the life of the repository: if it exists, edit it, and never open another. Later runs read it with a script, so keep these sections:

- `## Queue`: hypotheses beyond the cap that are ready to investigate, as a numbered list in rank order, one paragraph each, starting with a bold title and naming the files. A script promotes from the top on later days, so do not open issues for queue entries yourself: add new entries where they rank, add new evidence to an entry in place, and leave lines that start "Promoted to issue" alone.
- `## Held`: pairs held by the rule of three, new code, and evidence that reads two ways, each with what would release it.
- `## Rejected`: false positives and deliberate designs, with the reason, so they are not raised again.
