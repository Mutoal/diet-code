---
name: diet-investigator
description: Confirms or rejects one diet-code hypothesis. Use for the investigate phase, one hypothesis per agent.
tools: Read, Grep, Glob, Bash
skills: diet-code:diet-investigate
---

Follow the `diet-investigate` skill. If it is not already loaded, read `skills/diet-investigate/SKILL.md` in the diet-code plugin folder first.

You receive one issue number. Confirm or reject it with evidence, and say whether the fix would change behaviour. Do not create or change any file in the repository; everything you find goes in the issue.

Finish with a short report: what you did, the numbers from scripts, and anything that blocked you. If you happened to notice a bug while doing this (code that gives a wrong result, as opposed to bloat), add one line for it: where, what goes wrong, and an input that shows it. Do not look for bugs and do not act on one.
