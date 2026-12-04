---
name: diet-execute
description: Implements one specified bloat-removal ticket in small reversible steps and opens a pull request. Use in a diet-code run after specification, or when someone hands over a diet-code ticket to implement.
---

# diet-execute

Implement the sub-issues in order, smallest safe step at a time.

## Rules and why

- **Do not edit the acceptance criteria or the frozen tests.** If they look wrong, stop and comment on the issue. Changing them would make the result meaningless.
- **One step, run tests, commit.** Small steps keep every point revertible.
- **Mistake-proof (poka-yoke).** Before each commit, run the tests and `../../scripts/net_lines.py`. A step that adds production lines needs a reason in the commit message.
- **Do not add bloat while removing it.** New tests and docs should be as small as they can be while still doing their job.

## Output

A pull request linking the issue, with the Mikado steps as commits. Label the issue `diet:in-progress`. Never merge it yourself.
