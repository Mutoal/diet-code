---
name: diet-triage
description: Turns raw bloat signals into named, ranked refactoring hypotheses using a shared smell vocabulary. Use after diet-scan in a diet-code run, or when someone has scan output and wants to know what is worth fixing first.
---

# diet-triage

Turn signals into hypotheses a human would recognise, and rank them so the expensive phases only run on what matters.

## Name each hypothesis

Use the terms in `../../references/glossary.md` so issues read consistently across runs and people: shotgun surgery, divergent change, speculative generality, dead code, data clumps, duplicated knowledge (DRY), competing patterns, shallow modules, doc drift.

A hypothesis is a claim that can be proven wrong, e.g. "`formatPrice` in `web/` and `api/` encode the same rounding rule; only the API version is used."

## Rank by value (value engineering)

For each, ask: what function does this code serve, and what does it cost to keep? Then estimate:

- **Payoff**: production lines likely removed, cognitive load reduced, places a future change would have to touch.
- **Risk**: test coverage nearby, how central the code is.
- **Essential or accidental complexity** (Brooks): only accidental complexity is a target.

Skip anything already closed as rejected in the findings ledger unless the evidence has changed.

## Output

At most `max_deep_dives` hypotheses (from config), ranked. Each becomes an issue labelled `diet:hypothesis` with the signal evidence attached.
