# Evals

Regression and **data drift** checks for the SEC EDGAR demo dataset.

## Invoke

```text
/finance-data:evals
```

Or run directly:

```bash
cd plugins/finance-data
python validation/run_evals.py
python validation/run_evals.py --dry-run
python validation/run_evals.py --id apple_cik_lookup --json
```

## Files

| File | Role |
|------|------|
| `test-queries.yaml` | **Generated** — SQL + baselines (do not hand-edit) |
| `.env.example` | Snowflake credentials template |

## How it works

1. `generate_all.py` builds `test-queries.yaml` from:
   - Metric `verified_total` baselines in `edgar/semantic_layer/metrics/edgar_metrics.yml`
   - Extra anchor queries in `shared/generate.config.yaml` → `eval.extra_queries`
2. `run_evals.py` executes each `sql` block against Snowflake
3. Compares results to `expect` — reports pass/fail/drift

## vs data-agent

| Skill | Purpose |
|-------|---------|
| `/finance-data:data-agent` | Answer user questions, write SQL |
| `/finance-data:evals` | Run test queries, detect data drift |

## Refresh baselines

After intentional pipeline changes, update verified totals in the edgar semantic layer and re-run:

```bash
python validation/generate_all.py
python validation/run_evals.py
```
