---
name: diet-docs-sync
description: Keeps documentation, decision records and naming consistent with the code after changes, and keeps the canonical-patterns file current. Use at the end of a diet-code run, or whenever docs may have drifted from the code.
---

# diet-docs-sync

Docs are the memory that survives between agent sessions. If they are wrong, the next agent builds on a false picture.

## Do

- Update docs that mention symbols the run changed or removed. Delete docs for code that no longer exists rather than leaving them.
- Keep one ubiquitous language: the same domain term in code, docs and issues.
- Update `.diet-code/patterns.md` when a run settles on "the one way we do X here".
- Add a short decision record in `docs/decisions/` when an investigation found a non-obvious reason for code to exist.

## Do not

- Grow the docs. Prefer shorter and accurate over longer and complete. Doc lines are watched for bloat too.
