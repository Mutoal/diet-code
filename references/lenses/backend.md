# Lens: back end

Load when the repo has APIs, services or workers.

- Validation logic repeated across endpoints or layers.
- Endpoints, jobs and feature flags nobody calls any more (check logs and routing, not just static references).
- Schemas or types defined twice, once per side. Prefer one source and generate the rest.
- Thin pass-through layers (shallow modules) that add files without hiding anything.
- Several helpers for the same concern (dates, money, retries, logging).

Typical tools: vulture (Python), unused-code linters, jscpd, coverage reports to find unreached code.
