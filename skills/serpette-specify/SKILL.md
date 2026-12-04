---
name: serpette-specify
description: Writes the spec and locked acceptance criteria for a planned bloat removal and breaks it into an issue with sub-issues. Use in a serpette run after planning, or when someone wants a refactor turned into well-scoped tickets.
---

# serpette-specify

Fix the target before anyone starts building. Whoever implements must not be able to move the goalposts.

## Spec

- **Goal**: one sentence, e.g. "One rounding rule for prices, defined in `api/pricing`, used by web and API."
- **Acceptance criteria**: checkable statements a script or reviewer can confirm. Include at least one measurable reduction (lines, symbols, duplicate count) and "all characterisation tests pass unchanged".
- **Interfaces**: every public interface the plan touches, and for each whether it stays the same, changes or is removed. An interface not listed here must not change. This is the interface control that lets other teams and agents rely on the result.
- **Out of scope**: what must not change.
- **Baseline**: the commit the spec was written against.

## Traceability

Each acceptance criterion names the evidence it comes from (the signal and the confirmed hypothesis). Each sub-issue names the criterion it serves. Later, every commit names its sub-issue. This chain is what lets the verifier tell a planned change from scope creep, and lets a future session find out why a change was made.

## Tickets

Create the parent issue and one sub-issue per Mikado step (see `../serpette-run/references/platforms/` for the commands). Label the parent `serpette:specified`. Write each sub-issue exactly as the platform file says (on GitHub, a first line and a label): later runs find a step by those and by nothing else, so a step written another way is never closed.

## Fast-lane groups

When you are given a fast-lane issue body file instead of a planned issue, `../serpette-run/scripts/fast_lane.py` has already written the spec, and its acceptance criteria are a check the same script runs. Open one issue with the file's first line as the title and the rest as the body, unchanged, labelled `serpette:fast-lane` and `serpette:specified`. Write no sub-issues and no tests, and add or remove no item: the list was decided by rules, and a list that a model can adjust is no longer the same from run to run. Report the issue number.

## Locking

Write the characterisation tests now, as a separate sub-agent from the one that will implement. They describe the code as it is today, so do not change production code to make them pass. Commit them and record their hash in the issue. The verifier will check the hash is unchanged.
