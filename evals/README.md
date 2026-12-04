# Evals

Every change to a skill should be checked against these before merging, so the skills get better rather than just different.

## Plan

- `fixtures/`: small, deliberately bloated repositories with known problems planted in them, for example:
  - the same rule implemented on front end and back end, only one used
  - dead exports and an unused dependency
  - two competing data-fetching patterns
  - docs describing a function that was renamed
  - a function that looks dead but is called dynamically (should be rejected, not deleted)
- Each fixture lists its planted findings in `expected.yaml`.
- Score: findings caught, false positives, net production lines removed, tests still passing, cost per run.

Test cases follow the `claude plugin eval` folder layout so they can run in CI.
