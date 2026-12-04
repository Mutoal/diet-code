---
name: serpette-investigate
description: Deep-dives one bloat hypothesis to confirm or reject it before anything is changed, checking why the code exists. Use in a serpette run after triage, or whenever someone wants to know whether apparently duplicated or dead code is safe to remove.
---

# serpette-investigate

Confirm or reject one hypothesis. Rejection is a good outcome: it stops a bad deletion and teaches future runs.

## Chesterton's fence first

Before concluding something can go, find out why it is there:

- git blame and the commits/PRs that introduced it
- architecture decision records in `docs/decisions/`
- callers, including dynamic ones (reflection, string-based routing, config, other repos, scheduled jobs)

## Check what "duplicate" really means

DRY is about knowledge, not text. Two similar-looking functions can encode different rules that change for different reasons; merging them creates coupling. Two different-looking ones can encode the same rule. Look at bounded contexts and how each copy is used. A useful test is rate of change (shearing layers): if git history shows the copies changing at different times for different reasons, they are probably different knowledge that happens to look alike today.

Conway's law helps here: duplication often follows team or session boundaries. Note which one, since it tells the plan where the single source of truth should live.

## Will the fix change behaviour?

Removing dead code or merging identical copies leaves behaviour alone. Reconciling copies that have drifted does not: someone's numbers, validation or output will change, and which copy is right is a business decision. Where you can, run both versions on real inputs and record where they disagree.

If the fix would change what the system does or reports, add `serpette:needs-human` and state exactly what would change and for whom. Refactoring keeps behaviour; a tool that quietly changes a reported metric has stopped refactoring.

Add the label too when whether the fix is safe depends on something outside the repository (a partner who may still expect a file, a table someone may query directly). Say what you could not find out and where you looked. The planner turns it into a question for a person; do not word the question yourself.

## Output

Update the issue: `serpette:confirmed` with the evidence and the proposed single source of truth, or `serpette:rejected` with the reason. Add `serpette:needs-human` where it applies.

If you found a non-obvious reason for code to exist, put a proposed decision record in the issue under `## Proposed decision record`. Do not write files in the repository: several investigations run at once, and docs-sync commits the records on its own branch.
