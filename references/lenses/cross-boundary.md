# Lens: cross-boundary

Always load. The other lenses each look inside one part of the system; this one looks at the gaps between them, where duplication is most common and hardest to see. Each side looks fine on its own, and agents working in one side rarely read the other.

Look for the same piece of knowledge expressed on two sides of a boundary:

- Front end and back end: validation rules, formatting (money, dates), permission checks, enums and status lists, types that mirror an API schema.
- Application code and SQL: a business rule or metric computed in both.
- Service and service: copied clients, DTOs and helper modules.
- Code and config, code and docs: constants or limits stated in several places.
- Language and language: the same helper ported by hand (for example Python and TypeScript).

For each pair, record which side is actually used, which changes more often, and whether the two have drifted apart. Drift is the costly case: the copies now disagree and nobody decided that.

The usual fix is one source of truth with the other side generated or importing from it (schema-generated types, a shared package, an API that returns the formatted value). Put it in the more stable layer.

Signals: same or similar symbol names across top-level folders (`scripts/build_index.py --query` reports these), files on both sides that change together in git history, and identical literals such as regexes, limits and status strings.
