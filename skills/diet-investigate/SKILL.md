---
name: diet-investigate
description: Deep-dives one bloat hypothesis to confirm or reject it before anything is changed, checking why the code exists. Use in a diet-code run after triage, or whenever someone wants to know whether apparently duplicated or dead code is safe to remove.
---

# diet-investigate

Confirm or reject one hypothesis. Rejection is a good outcome: it stops a bad deletion and teaches future runs.

## Chesterton's fence first

Before concluding something can go, find out why it is there:

- git blame and the commits/PRs that introduced it
- architecture decision records in `docs/decisions/`
- callers, including dynamic ones (reflection, string-based routing, config, other repos, scheduled jobs)

## Check what "duplicate" really means

DRY is about knowledge, not text. Two similar-looking functions can encode different rules that change for different reasons; merging them creates coupling. Two different-looking ones can encode the same rule. Look at bounded contexts and how each copy is used. A useful test is rate of change (shearing layers): if git history shows the copies changing at different times for different reasons, they are probably different knowledge that happens to look alike today.

Conway's law helps here: duplication often follows team or session boundaries. Note which one, since it tells the plan where the single source of truth should live.

## Output

Update the issue: `diet:confirmed` with the evidence and the proposed single source of truth, or `diet:rejected` with the reason. Record any reason-for-existing you discovered as a short decision record so the next session knows.
