---
name: sec-edgar-dbt
description: Educational demo only. Use when explaining the demo dbt project layers (refined/analytics/metrics), selecting models by tag, or troubleshooting Snowflake PAT auth for dbt.
---

# SEC EDGAR dbt project

> **Educational demonstration only** — companion to a separate ingestion + dbt pipeline repo, not a supported product.

## Schemas (tag = schema name)

| Tag | Schema | Models |
|-----|--------|--------|
| `refined` | `finance.refined` | `ref_sec__*`, `ref_filings__*` |
| `analytics` | `finance.analytics` | `an_dim_*`, `an_fct_*` |
| `metrics` | `finance.metrics` | `mtr_*` |

## Commands

```bash
cd dbt/edgar_finance
export DBT_PROFILES_DIR=/path/to/dbt

dbt run --select tag:refined
dbt run --select tag:analytics
dbt run --select tag:metrics
dbt build --select tag:refined+
```

## Snowflake auth for dbt (MFA users)

- Use **PAT** in the `password` field — NOT login password, NOT `token:` field
- `profiles.yml`: `password: "{{ env_var('SNOWFLAKE_TOKEN') }}"`
- Load env: `set -a && source ingestion/.env && set +a`

## Model dependency flow

```
raw_sec / raw_filings
  → ref_sec__submissions, ref_sec__numeric_facts, ref_sec__tags, ref_sec__statement_lines
  → ref_filings__documents
  → an_dim_companies, an_dim_filings, an_fct_financial_facts, an_fct_statement_lines, an_fct_filings
  → mtr_company_annual_financials, mtr_company_quarterly_financials, mtr_filing_coverage
```

## Known limits

- `an_fct_filings` stores **metadata only** — full document text stays in `refined.ref_filings__documents`
- Filings >16MB VARCHAR: query `raw_filings.filings` chunks by `chunk_index`
