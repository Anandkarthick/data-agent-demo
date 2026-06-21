---
name: sec-edgar-data-model
description: Educational demo only. Use when explaining SEC EDGAR Snowflake table layout, AQFS files (SUB, NUM, TAG, PRE, FILINGS), join keys (ADSH, CIK), or which demo schema/layer to query.
---

# SEC EDGAR Snowflake data model

> **Educational demonstration only** — sample dataset, not production or investment guidance.

Demo layout: **structured financials** (XBRL numbers) + **unstructured filing text** in Snowflake database `finance`.

## Layer stack

```
raw_sec / raw_filings   ← ingestion (immutable)
        ↓
refined (ref_*)         ← clean, typed views
        ↓
analytics (an_*)        ← dims + facts (query here first)
        ↓
metrics (mtr_*)         ← pre-aggregated KPIs
```

## Raw tables (ingestion-owned)

| Schema | Table | One row = | Use for |
|--------|-------|-----------|---------|
| `raw_sec` | `sub` | one filing | company name, form, period, filed date |
| `raw_sec` | `num` | one dollar amount | revenue, net income, assets |
| `raw_sec` | `tag` | one XBRL concept definition | what a tag means |
| `raw_sec` | `pre` | one statement line | income statement layout |
| `raw_filings` | `filings` | one document chunk | full filing text (may be chunked) |

**Join key:** `adsh` (accession number) links everything. **Company key:** `cik`.

## NUM gotchas

- **`segments` empty** → consolidated company total (use for headline metrics)
- **`qtrs = 0`** → balance sheet snapshot; **`qtrs = 4`** → annual income statement duration
- Same tag appears many times per filing with different segment breakdowns

## Analytics tables (prefer these)

| Table | Grain | Use for |
|-------|-------|---------|
| `analytics.an_dim_companies` | cik | company list, filters |
| `analytics.an_dim_filings` | adsh | filing catalog, has_filing_text flag |
| `analytics.an_fct_financial_facts` | fact row | revenue, net income with labels |
| `analytics.an_fct_statement_lines` | statement line | how filings display financials |
| `analytics.an_fct_filings` | adsh | filing metadata (no full text — see refined) |

## Metrics tables (dashboards)

| Table | Grain |
|-------|-------|
| `metrics.mtr_company_annual_financials` | cik + fiscal_year |
| `metrics.mtr_company_quarterly_financials` | cik + fiscal_year + fiscal_period |
| `metrics.mtr_filing_coverage` | source_quarter |

## Full filing text

- Reassembled text: `refined.ref_filings__documents` (view) — join on `adsh`
- Very large filings (>16MB): read `raw_filings.filings` chunks ordered by `chunk_index`

## Example: Apple annual revenue

```sql
SELECT company_name, fiscal_year, revenue, net_income
FROM finance.metrics.mtr_company_annual_financials
WHERE cik = '0000320193'
ORDER BY fiscal_year DESC;
```
