# Revenue

## Covers
Consolidated revenue and sales amounts from XBRL filings.

## Semantic models
- **Primary:** `an_fct_financial_facts`
- **Join:** `an_dim_companies` on `cik` for company scoping

## Default metrics
- `consolidated_usd_amount` with revenue-specific `tag` filter

## Required concepts
1. **`consolidated_reporting`** — `is_consolidated = true`
2. **`primary_reporting_period`** — `period_end_date = filing_period_end_date`

## Common filters
- `tag = 'RevenueFromContractWithCustomerExcludingAssessedTax'` (ASC 606, most large filers)
- `unit_of_measure = 'USD'`
- `duration_quarters = 4` (annual) or `1` (quarterly)
- `fiscal_year` or explicit `period_end_date`
- Resolve company to `cik` first — never filter revenue by `company_name` alone

## Example questions
- What was Apple's consolidated USD revenue for fiscal year 2025?
- What is total consolidated revenue across all companies? (aggregate carefully)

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
- Open pipeline ≠ revenue — this is **reported** SEC data, not CRM bookings.
- Segment revenue rows require `is_consolidated = false` — do not mix with consolidated totals.
- Tag names differ across filers and accounting standards; verify `tag` for non-US-GAAP filers.
- Demo dataset is a subset of quarters — totals are not the full SEC corpus.
