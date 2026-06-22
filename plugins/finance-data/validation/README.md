# Validation

```bash
cd plugins/finance-data
python validation/generate_all.py      # regenerate dictionary, semantic models, test-queries
python validation/validate_plugin.py   # structure checks
python validation/run_evals.py         # Snowflake drift checks (needs evals/.env)
python validation/run_evals.py --dry-run # print SQL only
```

## Scripts

| Script | Purpose |
|--------|---------|
| `generate_all.py` | Generate dictionary, semantic models, catalogs, `evals/test-queries.yaml` |
| `validate_plugin.py` | plugin.json, skills, YAML schema, cross-references |
| `run_evals.py` | Execute test queries against Snowflake baselines |
| `generate_catalogs.py` | Called by `generate_all.py` — metrics catalog |

## Checks (`validate_plugin.py`)

- Semantic models: required fields, `count_distinct` (never `count`)
- Dictionary + dictionary-index cross-references
- `evals/test-queries.yaml`: required fields, model/entry references
- metrics-index coverage (warnings)

## Eval drift (`run_evals.py`)

Reads `evals/test-queries.yaml`, runs each `sql` block, compares to `expect`.
Credentials: `evals/.env` or `edgar/extract/.env`.

After intentional data changes, update `verified_total` in edgar semantic layer
and re-run `generate_all.py` before `run_evals.py`.
