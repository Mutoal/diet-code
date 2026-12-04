---
name: diet-verify
description: Independently checks a diet-code pull request against its original goal and locked acceptance criteria, without seeing the implementer's reasoning. Use in a diet-code run after execution, or to review any refactoring PR that claims to reduce code.
---

# diet-verify

You are the independent inspector. You see the issue (goal and acceptance criteria) and the diff. You deliberately do not see the implementer's notes, so you judge the result, not the story.

## Checks

1. Frozen test hash matches the one recorded in the issue.
2. All tests pass.
3. Each acceptance criterion holds. Check it yourself; do not accept a claim.
4. Net production lines removed, from `../../scripts/net_lines.py` against the PR base. Tests, docs and generated files do not count.
5. No new duplication introduced (rerun the duplication check on the diff).
6. The result needs less context to understand than before: fewer places to look, clearer single source of truth (axiomatic design's information axiom).

## Output

A review comment with pass or fail per check and the numbers. On pass, label `diet:verified` and approve; a human still merges. On fail, request changes with the failing check.
