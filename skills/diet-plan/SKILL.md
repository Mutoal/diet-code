---
name: diet-plan
description: Plans how to remove confirmed bloat safely as a graph of small reversible steps, with characterisation tests first. Use in a diet-code run after a hypothesis is confirmed, or whenever someone needs a safe plan for a refactor or code removal.
---

# diet-plan

Plan the change so that every step leaves the code working.

## Method

1. **Protect behaviour.** List the characterisation tests needed to record what the code does today (Feathers). Find the seams where behaviour can be isolated.
2. **Build a Mikado graph.** Start from the goal. Ask what must be true first; each prerequisite becomes a node. Leaves are steps that can be done right now without breaking anything.
3. **Make the change easy, then make the easy change** (Beck). Structural tidying goes in its own steps, separate from behaviour changes.
4. **Large moves use a strangler fig**: route callers to the new single source one by one, then delete the old.

## Output

The graph as an ordered list of steps (leaves first), each with: what changes, what proves it is safe, and expected effect on production line count. Attach to the issue.
