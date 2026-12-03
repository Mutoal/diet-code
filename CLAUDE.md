# Working on diet-code

This repo is itself the product: skills that remove bloat. Hold it to the same standard.

- Keep each `SKILL.md` short (well under 500 lines). Move detail into `references/` and load it only when needed.
- Write instructions that explain why, not walls of MUSTs.
- Anything deterministic (diffs, counts, indexes, thresholds) belongs in `scripts/`, not in model instructions.
- `agents/` holds one sub-agent per phase. Keep them thin: role, inputs and limits only. The method lives in the skill.
- Shared references live at the repo root in `references/`; skills point to them with relative paths such as `../../references/glossary.md`.
- Every change to a skill should be checked against `evals/` before merging.
- Use the vocabulary in `references/glossary.md` consistently across skills.
