# Filings

## Covers
EDGAR submissions (10-K, 10-Q), accession numbers (ADSH), filing dates, narrative text availability.

## Semantic models
- **Primary:** `an_dim_filings`
- **Join:** `an_dim_companies` on `cik`; `an_fct_financial_facts` on `adsh`

## Default metrics
- `filing_count` — distinct filings in the dataset
- `filings_with_text_count` — filings with full narrative text loaded
- `filings_with_facts_count` — filings containing XBRL facts

## Common filters
- `form = '10-K'` or `form = '10-Q'`
- `has_filing_text = true` for searchable narrative
- `filed_date`, `fiscal_year`, `fiscal_period`
- `source_quarter` for demo corpus scope

## Example questions
- How many EDGAR filings are in the dataset?
- What is Apple's most recent 10-K accession number?
- How many filings have narrative text available?

## Example SQL
```sql
SELECT COUNT(DISTINCT adsh) AS filing_count
FROM finance.analytics.an_dim_filings
WHERE has_filing_text = true;
```

## Traps
- **ADSH** is the filing key — not form type or filed date alone.
- Use `count(distinct adsh)`, not `count(*)`.
- `has_filing_text` is false for most filings in the demo (~700 of ~38K have text).
- For "latest filing", always `ORDER BY filed_date DESC` with a `form` filter.
