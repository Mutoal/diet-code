# Lens: data and dbt

Load when the repo has SQL models, pipelines or a semantic layer.

- **Metric drift**: the "same" metric computed slightly differently in two models. The highest-value finding in data repos.
- Models with no downstream consumers in lineage (dead models).
- Repeated CTEs or joins that should be one shared model.
- Business logic duplicated between SQL and application code.
- Definitions that belong in a semantic layer so they exist once.

Typical tools: dbt lineage (manifest.json), sqlfluff, column-level lineage tools.
