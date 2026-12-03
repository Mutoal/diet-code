---
name: diet-specify
description: Writes the spec and locked acceptance criteria for a planned bloat removal and breaks it into an issue with sub-issues. Use in a diet-code run after planning, or when someone wants a refactor turned into well-scoped tickets.
---

# diet-specify

Fix the target before anyone starts building. Whoever implements must not be able to move the goalposts.

## Spec

- **Goal**: one sentence, e.g. "One rounding rule for prices, defined in `api/pricing`, used by web and API."
- **Acceptance criteria**: checkable statements a script or reviewer can confirm. Include at least one measurable reduction (lines, symbols, duplicate count) and "all characterisation tests pass unchanged".
- **Out of scope**: what must not change.

## Tickets

Create the parent issue and one sub-issue per Mikado step (see `../../references/platforms/` for the commands). Label the parent `diet:specified`.

## Locking

Write the characterisation tests now, as a separate sub-agent from the one that will implement. Commit them and record their hash in the issue. The verifier will check the hash is unchanged.
