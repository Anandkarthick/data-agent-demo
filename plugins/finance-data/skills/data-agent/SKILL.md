---
name: data-agent
description: >
  Use when answering SEC EDGAR analytics questions, writing SQL from semantic models,
  resolving business terms via the data dictionary, or validating query logic.
  Router skill — start here.
---

# Data agent (entrypoint)

## Purpose

Translate natural-language analytics questions into correct, grain-safe SQL using:

1. **Dictionary** — what business terms mean (entity, metric, concept, status)
2. **Dictionary index** — keyword/alias routing from user language → dictionary entries
3. **Semantic models** — tables, grain, joins, measures
4. **Query rules** — validation and safety

All dictionary and semantic artifacts are **generated** from `edgar/semantic_layer/`.
Run `python validation/generate_all.py` after source changes.

## When to trigger

- User asks for metrics, counts, trends, or entity lookups on SEC EDGAR data
- User mentions companies, CIK, filings, ADSH, XBRL facts, revenue, assets
- User needs SQL against `finance.analytics.*` tables

## Approved data sources

| Allowed | Not allowed |
|---------|-------------|
| `qualified_table` from `shared/semantic/models/an_*.yaml` | Raw staging (`staging.*`) |
| Metrics from `edgar_metrics.yml` / `metrics-index.yaml` | Ad-hoc tables not in semantic catalog |
| Joins in `semantic-models-translation.md` | `count(*)` on dimension/fact tables |

## Query workflow

```
1. Tokenize user question → shared/dictionary/dictionary-index.yaml
   (index[].term + aliases → entry_id, type, category, domains)
2. Load full entry → shared/dictionary/data-dictionary.yaml
3. Route domain → shared/semantic/domain-mapping.md
4. Select semantic model(s) → use_for / avoid_for from generated YAML
5. Read topic brief if domain matches → references/topics/<domain>.md
6. Read shared/semantic/models/<name>.yaml for grain, keys, measures
7. Write SQL → references/query/
8. Self-validate → references/query/validation-checklist.md
9. Score confidence → references/confidence/rules.md
10. Present result → format below (templates in references/confidence/templates/)
```

## Data dictionary schema

Each entry in `data-dictionary.yaml` has `type`:

| type | Meaning | Example |
|------|---------|---------|
| `entity` | Business object with stable ID | `company` → `cik`, `filing` → `adsh` |
| `metric` | Aggregated measure with SQL patterns | `company_count`, `consolidated_usd_amount` |
| `concept` | Workflow/rule the agent must apply | `consolidated_reporting`, `primary_reporting_period` |
| `status` | Finite boolean/state dimension | `has_filing_text`, `is_consolidated` |

`dictionary-index.yaml` is generated **from** `data-dictionary.yaml` — it indexes
entry ids, aliases, and definition keywords so user queries map to the right
entry and domain without reading the full dictionary first.

## Domain routing

| If question about… | Domain | Semantic model | Topic brief |
|--------------------|--------|----------------|-------------|
| Companies, CIK, tickers | `corporate_registry` | `an_dim_companies` | `references/topics/companies.md` |
| Filings, 10-K/10-Q, text | `regulatory_reporting` | `an_dim_filings` | `references/topics/filings.md` |
| Revenue, assets, XBRL facts | `financial_reporting` | `an_fct_financial_facts` | `references/topics/financial-facts.md` or `revenue.md` |

See `shared/semantic/domain-mapping.md` for full routing.

## Choosing semantic models

1. Match **domain** from dictionary entry `domains` or `domain-mapping.md`
2. Read each candidate's `use_for`, `avoid_for`, `caveats`
3. Prefer the model whose **grain** matches the question
4. Join via documented `join_keys` only (`cik`, `adsh`)

## Confidence framework

> **Mandatory:** Every output artifact includes a confidence grade with score and reason.
> Full rules: `references/confidence/rules.md`

### Grade scale

| Grade | Score | Badge | Meaning |
|-------|-------|-------|---------|
| A | 95–100 | 🟢 | Safe to act on |
| B | 85–94 | 🔵 | Minor caveat |
| C | 70–84 | 🟡 | Review before acting |
| D | 50–69 | 🟠 | Directional only |
| F | &lt; 50 | 🔴 | Do not present as final |

### Scoring (start at 100, subtract penalties)

Compute penalty breakdown across five dimensions **before** presenting:

1. **Metric resolution** — dictionary match vs inferred vs missing
2. **Query construction** — semantic model vs raw vs improvised joins
3. **Filter completeness** — gotchas applied vs assumed vs missing scope
4. **Data freshness** — report "data as of"; penalize only unexpected staleness
5. **Sanity check** — plausible results vs suspicious surprises

### Badge format (required)

```
{visual} **{Grade} ({score}%)** — {one-line reason}
```

Never show a bare letter grade. Examples:

- 🟢 **A (99%)** — semantic model, verified filters, sanity checks passed
- 🔵 **B (91%)** — one filter assumed, otherwise semantic-model backed
- 🟡 **C (76%)** — raw table query and ambiguous metric definition

### Multi-metric rule

- Grade each metric independently
- **Overall grade = lowest metric grade**
- Name which metric lowered overall confidence

### Grade-based behavior

| Grade | Behavior |
|-------|----------|
| A | Present confidently; "data as of" only |
| B | One-line caveat |
| C | Explicit caveat; recommend verification |
| D | Directional only; user must verify |
| F | Do not present as final; offer next validation step |

### Artifact gates

| Artifact | Rule |
|----------|------|
| Metric answer | Always include badge |
| Summary / pulse | Overall = lowest metric; offer drill-downs |
| Investigation | Grade the **conclusion**, not just the query |
| Scheduled query | Warn before scheduling if below B |
| Data extract | **Block delivery** at C or below |

### Raising confidence

When below A, suggest: add semantic model, confirm denominator, add dictionary entry, validate join path, pin eval test query, confirm freshness.

## Result presentation

Structure every answer so the user knows **what** the number means, **how** it was computed, and **how much** to trust it.

### Metric answer (single metric)

Order:

1. **Scope / grain** — who or what is included
2. **Value** — number; comparison if available (WoW, YoY)
3. **Definition** — plain English
4. **Formula** — readable aggregation (e.g. distinct users)
5. **Filters applied** — date range, variant, scope
6. **Data as of** — freshness timestamp
7. **Confidence badge** — visual + grade + score + reason

Template: `references/confidence/templates/metric-answer.md`

**Dummy example:**

> Across all customers: active users are 12,400, up 8% WoW. **Definition:** users who met the active-user criteria in the selected period. **Formula:** distinct active users. **Confidence:** 🟢 **A (99%)** — semantic model, verified filters.

### Summary / pulse answer

1. State scope
2. Headline metrics one by one (value, direction, % change, per-metric badge)
3. Flag notable movements
4. Overall confidence (= lowest metric grade)
5. Data as of
6. Offer drill-down suggestions

Template: `references/confidence/templates/summary-answer.md`

### Investigation answer

1. State conclusion first
2. List evidence (with sources)
3. State caveats
4. Grade the **conclusion**
5. If below A: say what would raise confidence

Template: `references/confidence/templates/investigation-conclusion.md`

### Scheduled query

1. Grade baseline query before scheduling
2. If below B: warn user before freezing schedule

Template: `references/confidence/templates/scheduled-query-baseline.md`

### Data extract

1. Run extract checklist
2. Deliver only at A or B
3. Block at C or below; request validation

Template: `references/confidence/templates/data-extract-checklist.md`

## Safety boundaries

- **Identifiers** — use `cik` and `adsh`, not display names
- **Counts** — `count(distinct <grain_key>)`, never `count(*)`
- **Financial facts** — apply `primary_reporting_period` and `consolidated_reporting` concepts
- **No unsupported sources** — if not in catalog, say so and stop

## Plugin layout

```
finance-data/
├── shared/
│   ├── generate.config.yaml     ← source path to edgar semantic_layer
│   ├── dictionary/              ← GENERATED
│   └── semantic/models/           ← GENERATED
├── skills/data-agent/
│   ├── SKILL.md                   ← this file
│   └── references/
│       ├── confidence/            ← grading rules + answer templates
│       ├── catalog/               ← generated
│       ├── catalogs/              ← generated
│       └── query/                 ← SQL rules
├── validation/
│   ├── generate_all.py            ← run this to regenerate everything
│   └── validate_plugin.py
└── evals/
```

## Key files

| Path | Role |
|------|------|
| `shared/dictionary/dictionary-index.yaml` | Keyword/alias router (generated from dictionary) |
| `shared/dictionary/data-dictionary.yaml` | Full entity/metric/concept/status definitions |
| `shared/semantic/models/an_*.yaml` | Table contracts |
| `references/confidence/rules.md` | Confidence scoring and grade behavior |
| `references/catalogs/metrics-index.yaml` | Metric registry |
