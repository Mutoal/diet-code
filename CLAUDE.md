# Working on serpette

This repo is itself the product: skills that remove bloat. Hold it to the same standard.

- Keep each `SKILL.md` short (well under 500 lines). Move detail into `references/` and load it only when needed.
- Write instructions that explain why, not walls of MUSTs.
- Anything deterministic (diffs, counts, indexes, thresholds) belongs in `scripts/`, not in model instructions.
- `agents/` holds one sub-agent per phase. Keep them thin: role, inputs and limits only. The method lives in the skill.
- Shared references live at the repo root in `references/`; skills point to them with relative paths such as `../../references/glossary.md`.
- Every change to a skill should be checked against `evals/` before merging.
- Use the vocabulary in `references/glossary.md` consistently across skills.
- The version is written in three manifests (`.claude-plugin/plugin.json`, `plugin.json`, `package.json`) because each host reads its own. Change all three together; `python evals/test_manifests.py` fails when they differ.

## Narrow the cone

The same prompt does not give the same run twice. Write skills so the spread of outcomes is small and centred, even at some cost to the best case:

- Fix what can be fixed: the order of steps, the output format, the labels, the defaults. Every choice left open is a place where runs diverge.
- Let scripts decide anything that can be counted or compared.
- Say what to do when unsure, and make that the safe choice: hold, label for a person, stop the line.
- Judge a change to a skill by the spread over several runs on the fixture (see `evals/README.md`), not by one good run. A change that raises the average and widens the spread is not an improvement.
