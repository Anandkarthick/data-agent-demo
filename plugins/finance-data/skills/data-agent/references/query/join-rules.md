# Join rules

1. Only join paths listed in `semantic-models-translation.md` or semantic YAML `join_keys`
2. Join on **entity keys** (`cik`, `adsh`) — not display names
3. Dimension tables → fact tables (many facts to one dimension)
4. When unsure, state join direction and grain impact

## Valid paths (SEC EDGAR demo)

| Left | Right | Key | Direction |
|------|-------|-----|-----------|
| `an_dim_filings` | `an_dim_companies` | `cik` | many filings → one company |
| `an_fct_financial_facts` | `an_dim_filings` | `adsh` | many facts → one filing |
| `an_fct_financial_facts` | `an_dim_companies` | `cik` | many facts → one company |

Prefer joining facts → dimensions. When joining companies → filings → facts, aggregate at the correct grain before widening.

## Anti-patterns

- Joining on `company_name` instead of `cik`
- Joining facts to facts without an aggregation plan
- `count(*)` on dimension or fact tables — use `count(distinct <grain_key>)`
- Summing financial facts without `is_consolidated` and period filters
- Cross join "to be safe"
