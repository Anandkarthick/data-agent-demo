---
name: sec-edgar-query
description: Educational demo only. Use when writing sample SQL against SEC EDGAR Snowflake data, illustrating revenue/net income lookups, filing metadata, or joining structured facts with narratives.
---

# SEC EDGAR query patterns

> **Educational demonstration only** — verify all results against official SEC filings.

Default database: **`finance`**. Prefer **analytics** and **metrics** schemas unless exploring raw tables for learning.

## Find a company

```sql
SELECT cik, company_name, sic, latest_filing_date
FROM finance.analytics.an_dim_companies
WHERE company_name ILIKE '%apple%';
```

## Annual KPIs (easiest)

```sql
SELECT cik, company_name, fiscal_year, revenue, net_income, total_assets, eps_basic
FROM finance.metrics.mtr_company_annual_financials
WHERE cik = '0000320193'
ORDER BY fiscal_year DESC;
```

## Quarterly trends

```sql
SELECT fiscal_year, fiscal_period, revenue, net_income
FROM finance.metrics.mtr_company_quarterly_financials
WHERE cik = '0000320193'
ORDER BY fiscal_year DESC, fiscal_period;
```

## Custom fact lookup (any tag)

```sql
SELECT company_name, form, fiscal_year, tag_label, period_end_date, value
FROM finance.analytics.an_fct_financial_facts
WHERE cik = '0000320193'
  AND is_consolidated
  AND duration_quarters = 4
  AND tag IN ('NetIncomeLoss', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'Revenues')
ORDER BY filed_date DESC, tag;
```

## Income statement layout

```sql
SELECT line_number, presentation_label, tag_label
FROM finance.analytics.an_fct_statement_lines
WHERE cik = '0000320193'
  AND statement_type = 'IS'
  AND form = '10-K'
ORDER BY line_number;
```

## Structured + unstructured join

```sql
SELECT
    m.company_name,
    m.form,
    m.filed_date,
    m.total_char_count,
    m.url
FROM finance.analytics.an_fct_filings m
WHERE m.cik = '0000320193'
ORDER BY m.filed_date DESC;
```

Full text (when under size limit):

```sql
SELECT d.document
FROM finance.analytics.an_fct_filings m
JOIN finance.refined.ref_filings__documents d USING (adsh)
WHERE m.cik = '0000320193'
  AND NOT m.exceeds_table_varchar_limit
ORDER BY m.filed_date DESC
LIMIT 1;
```

## Rules

1. Filter `is_consolidated = true` for company-wide totals
2. Match `duration_quarters` to the metric type (0 = balance sheet, 4 = annual P&L)
3. Use `metrics.*` for standard KPIs; use `an_fct_financial_facts` for ad-hoc tags
4. Do not assume every filing has text — check `has_filing_text` on `an_dim_filings`
