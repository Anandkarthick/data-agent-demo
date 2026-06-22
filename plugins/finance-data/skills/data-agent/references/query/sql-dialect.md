# SQL dialect rules

- Default dialect: **Snowflake** (adjust per deployment)
- Use qualified table names: `database.schema.table`
- Identifiers: lowercase snake_case unless source is uppercase
- Dates: `date_trunc('day', col)`, explicit timezone if needed
- Booleans: `= true` / `= false`, not `IS 1`

## Aggregation rules

- Counts: **`count(distinct <grain_key>)`** — never `count(*)`
- Rates: numerator / denominator — document both
- Sums: only on measures marked `agg: sum` in semantic YAML

## Unsupported

- `staging.*` unless added to semantic catalog
- `raw.*` unless explicitly approved in topic brief
- PII columns unless user requests and policy allows
