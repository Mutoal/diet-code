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

## Where the single source of truth goes

- **Evolve, don't rewrite (Gall's law).** A complex system that works grew from a simple one that worked. Pick the copy that is already in use and tested as the survivor and move callers to it. Do not design a new third version to replace both.
- **Respect rates of change (shearing layers).** Code that changes weekly and code that changes yearly should not be merged into one unit, even when they look alike today. Put shared knowledge in the slower, more stable layer and let the fast layer depend on it, never the reverse.
- **Keep the interface small.** The result should be a deeper module: less to know from outside than before.

## Output

The graph as an ordered list of steps (leaves first), each with: what changes, what proves it is safe, and expected effect on production line count. List every public interface the plan touches (exported functions, API routes, schemas, CLI flags). Attach to the issue.
