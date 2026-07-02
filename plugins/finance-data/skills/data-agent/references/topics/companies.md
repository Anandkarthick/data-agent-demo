# Companies

## Covers
Public company identity, CIK lookups, issuer counts, company metadata.

## Semantic models
- **Primary:** `an_dim_companies`
- **Join:** `an_dim_filings`, `an_fct_financial_facts` on `cik`

## Default metrics
- `company_count` — distinct CIKs in the demo dataset
- `companies_with_filings_count` — issuers with at least one filing
- `companies_with_facts_count` — issuers with XBRL facts

## Common filters
- `company_name ILIKE '%...%'` for name search (return `cik`, not name alone)
- `filer_status`, `business_country`, `business_state`

## Example questions
- How many public companies are in the dataset?
- What is Apple's CIK?
- How many companies have at least one filing?

## Example SQL
```sql
SELECT cik
FROM finance.analytics.an_dim_companies
WHERE company_name ILIKE '%APPLE%'
LIMIT 1;
```

## Traps
- **CIK** is the stable identifier — not `company_name` (names change, duplicates exist).
- Use `count(distinct cik)`, not `count(*)`.
- Name search is fuzzy; confirm the CIK before joining to facts.
