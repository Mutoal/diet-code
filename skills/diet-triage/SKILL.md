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

Skip anything already closed as rejected in the findings ledger unless the evidence has changed.

## Output

At most `max_deep_dives` hypotheses (from config), ranked. Each becomes an issue labelled `diet:hypothesis` with the signal evidence attached. Everything else worth keeping goes in one ledger issue labelled `diet:ledger`, not one each: hypotheses beyond the cap (in rank order, so the next run can start from them) and pairs held by the rule of three.

## Account for every signal

A signal that ends up nowhere is lost without a trace, and nobody can tell a decision from an oversight. So every signal in `.diet-code/signals.json` gets exactly one disposition, even the dull ones. Write the ids of the signals behind each hypothesis issue and each ledger item into that issue's text (a line `Signals: S-1a2b3c4d S-5e6f7a8b`), so a later run can match them. Then write `.diet-code/dispositions.txt`, one line per signal, in one of three forms:

```
S-1a2b3c4d issue 4
S-5e6f7a8b ledger
S-9c0d1e2f discard hotspot alone, no smell behind it
```

A signal that supports two issues goes to the one it supports most. When unsure between ledger and discard, choose ledger. Discard is for false positives, traps explained by a decision record, and context signals that are not findings (hotspots, co-change); the reason says which.

Run `python ../../scripts/scan.py --account`. It refuses and names each signal that is missing, listed twice or badly recorded; fix those and run it again until it prints the counts. Run before the file exists, it lists every signal with its id, which is a convenient worksheet. Report the line it prints.
