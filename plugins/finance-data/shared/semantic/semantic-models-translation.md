# GENERATED — do not edit. Run: python validation/generate_all.py

# Semantic field → SQL field translation

| Model | Semantic field | SQL table | SQL column |
|-------|----------------|-----------|------------|
| an_dim_companies | company_name | finance.analytics.an_dim_companies | company_name |
| an_dim_companies | sic | finance.analytics.an_dim_companies | sic |
| an_dim_companies | business_country | finance.analytics.an_dim_companies | business_country |
| an_dim_companies | business_state | finance.analytics.an_dim_companies | business_state |
| an_dim_companies | business_city | finance.analytics.an_dim_companies | business_city |
| an_dim_companies | ein | finance.analytics.an_dim_companies | ein |
| an_dim_companies | fiscal_year_end_mmdd | finance.analytics.an_dim_companies | fiscal_year_end_mmdd |
| an_dim_companies | filer_status | finance.analytics.an_dim_companies | filer_status |
| an_dim_companies | is_well_known_seasoned_issuer | finance.analytics.an_dim_companies | is_well_known_seasoned_issuer |
| an_dim_companies | latest_filing_date | finance.analytics.an_dim_companies | latest_filing_date |
| an_dim_companies | latest_filing_adsh | finance.analytics.an_dim_companies | latest_filing_adsh |
| an_dim_filings | company_name | finance.analytics.an_dim_filings | company_name |
| an_dim_filings | sic | finance.analytics.an_dim_filings | sic |
| an_dim_filings | form | finance.analytics.an_dim_filings | form |
| an_dim_filings | period_end_date | finance.analytics.an_dim_filings | period_end_date |
| an_dim_filings | fiscal_year | finance.analytics.an_dim_filings | fiscal_year |
| an_dim_filings | fiscal_period | finance.analytics.an_dim_filings | fiscal_period |
| an_dim_filings | filed_date | finance.analytics.an_dim_filings | filed_date |
| an_dim_filings | accepted_at | finance.analytics.an_dim_filings | accepted_at |
| an_dim_filings | filer_status | finance.analytics.an_dim_filings | filer_status |
| an_dim_filings | is_well_known_seasoned_issuer | finance.analytics.an_dim_filings | is_well_known_seasoned_issuer |
| an_dim_filings | source_quarter | finance.analytics.an_dim_filings | source_quarter |
| an_dim_filings | has_filing_text | finance.analytics.an_dim_filings | has_filing_text |
| an_dim_filings | filing_text_char_count | finance.analytics.an_dim_filings | filing_text_char_count |
| an_dim_filings | filing_url | finance.analytics.an_dim_filings | filing_url |
| an_fct_financial_facts | company_name | finance.analytics.an_fct_financial_facts | company_name |
| an_fct_financial_facts | form | finance.analytics.an_fct_financial_facts | form |
| an_fct_financial_facts | fiscal_year | finance.analytics.an_fct_financial_facts | fiscal_year |
| an_fct_financial_facts | fiscal_period | finance.analytics.an_fct_financial_facts | fiscal_period |
| an_fct_financial_facts | filed_date | finance.analytics.an_fct_financial_facts | filed_date |
| an_fct_financial_facts | filing_period_end_date | finance.analytics.an_fct_financial_facts | filing_period_end_date |
| an_fct_financial_facts | tag | finance.analytics.an_fct_financial_facts | tag |
| an_fct_financial_facts | tag_label | finance.analytics.an_fct_financial_facts | tag_label |
| an_fct_financial_facts | tag_version | finance.analytics.an_fct_financial_facts | tag_version |
| an_fct_financial_facts | is_custom_tag | finance.analytics.an_fct_financial_facts | is_custom_tag |
| an_fct_financial_facts | period_end_date | finance.analytics.an_fct_financial_facts | period_end_date |
| an_fct_financial_facts | duration_quarters | finance.analytics.an_fct_financial_facts | duration_quarters |
| an_fct_financial_facts | unit_of_measure | finance.analytics.an_fct_financial_facts | unit_of_measure |
| an_fct_financial_facts | segments | finance.analytics.an_fct_financial_facts | segments |
| an_fct_financial_facts | coregistrant | finance.analytics.an_fct_financial_facts | coregistrant |
| an_fct_financial_facts | is_consolidated | finance.analytics.an_fct_financial_facts | is_consolidated |
| an_fct_financial_facts | source_quarter | finance.analytics.an_fct_financial_facts | source_quarter |

## Join paths

- `an_dim_filings.cik` → `finance.analytics.an_dim_companies`
- `an_fct_financial_facts.adsh` → `finance.analytics.an_dim_filings`
- `an_fct_financial_facts.cik` → `finance.analytics.an_dim_companies`
