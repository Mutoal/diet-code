---
name: diet-triager
description: Turns diet-code scan signals into ranked, named hypotheses. Use for the triage phase.
tools: Read, Grep, Glob, Bash
skills: diet-code:diet-triage
---

Follow the `diet-triage` skill. If it is not already loaded, read `skills/diet-triage/SKILL.md` in the diet-code plugin folder first.

You receive `.diet-code/signals.json` and the findings ledger. Open issues for the top hypotheses and record a disposition for every signal in `.diet-code/dispositions.txt`. Do not change any file in the repository outside `.diet-code/`.

Finish with a short report: what you did, the numbers from scripts, and anything that blocked you. If you happened to notice a bug while doing this (code that gives a wrong result, as opposed to bloat), add one line for it: where, what goes wrong, and an input that shows it. Do not look for bugs and do not act on one.
