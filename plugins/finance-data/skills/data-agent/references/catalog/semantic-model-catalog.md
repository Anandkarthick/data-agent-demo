# Semantic model catalog
<!-- GENERATED — do not edit. Run: python validation/generate_all.py -->

| Model | Source table | Grain | Domains |
|-------|--------------|-------|---------|
| an_dim_companies | finance.analytics.an_dim_companies | one row per cik | corporate_registry, identity |
| an_dim_filings | finance.analytics.an_dim_filings | one row per adsh | regulatory_reporting, filings |
| an_fct_financial_facts | finance.analytics.an_fct_financial_facts | one row per adsh + tag + tag_version + period_end_date + duration_quarters + unit_of_measure + segments + coregistrant
 | financial_reporting, xbrl |

