# Financial facts (XBRL)

## Covers
Numeric line items from SEC filings — revenue, assets, EPS, segment data.

## Semantic models
- **Primary:** `an_fct_financial_facts`
- **Join:** `an_dim_filings` on `adsh`; `an_dim_companies` on `cik`
- **Avoid:** `an_dim_filings` for row-level amounts — use the fact table

## Default metrics
- `financial_fact_count` — total XBRL facts in the dataset
- `consolidated_usd_amount` — sum of consolidated USD values (requires filters)
- `facts_per_filing` — average facts per filing

## Required concepts
Always apply for headline financial amounts:
1. **`consolidated_reporting`** — `is_consolidated = true`
2. **`primary_reporting_period`** — `period_end_date = filing_period_end_date`

## Common filters
- `tag` — XBRL concept (e.g. `RevenueFromContractWithCustomerExcludingAssessedTax`)
- `unit_of_measure = 'USD'`
- `duration_quarters = 4` for annual; `1` for quarterly
- `fiscal_year`, `period_end_date`

## Example questions
- How many XBRL financial facts are in the dataset?
- What was Apple's consolidated USD revenue for fiscal year 2025?

## Example SQL
```sql
SELECT SUM(value) AS revenue
FROM finance.analytics.an_fct_financial_facts
WHERE cik = '0000320193'
  AND tag = 'RevenueFromContractWithCustomerExcludingAssessedTax'
  AND is_consolidated = true
  AND unit_of_measure = 'USD'
  AND period_end_date = filing_period_end_date
  AND duration_quarters = 4
  AND fiscal_year = '2025';
```

## Traps
- Facts are **one row per tag + period + unit + segments** — aggregate with `SUM`, never `count(*)`.
- Segment rows (`is_consolidated = false`) double-count if summed with consolidated rows.
- Comparative prior-year columns share a filing — use `period_end_date = filing_period_end_date`.
- Revenue tag varies by filer; confirm `tag` for the company and period.
