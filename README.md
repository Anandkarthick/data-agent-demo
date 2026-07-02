# data-agent-demo

> **Educational template only.** See [DISCLAIMER.md](DISCLAIMER.md).

A [Claude Code](https://docs.anthropic.com/en/docs/claude-code) plugin marketplace that ships a reusable **analytics data agent** pattern. The `finance-data` plugin answers natural-language questions about a **SEC EDGAR demo dataset** in Snowflake by routing through a business dictionary and semantic models — not by improvising SQL from scratch.

## What you get

| Skill | Invoke | Purpose |
|-------|--------|---------|
| **data-agent** | `/finance-data:data-agent` | Answer analytics questions, write grain-safe SQL |
| **evals** | `/finance-data:evals` | Run regression queries, detect data drift |

Example prompts once installed:

```text
How many public companies are in the EDGAR demo dataset?
What is Apple's CIK?
What was Apple's consolidated USD revenue for fiscal year 2025?
How many filings have narrative text available?
```

The agent reads dictionary entries, semantic model contracts, join rules, and confidence grading rules before writing SQL. See `plugins/finance-data/skills/data-agent/SKILL.md` for the full workflow.

## Prerequisites

| Requirement | Required for |
|-------------|--------------|
| **Claude Code** with plugin support | Installing and invoking skills |
| **Python 3** + `pyyaml` | Running validation / generation scripts |
| **Snowflake** credentials | Live eval drift checks only (`run_evals.py`) |
| **[edgar](https://github.com/Anandkarthick/edgar) repo** (sibling checkout) | Regenerating dictionary / semantic artifacts only |

The plugin ships with **pre-generated** dictionary and semantic model files, so you can install and use the skills without Snowflake or the edgar repo. Snowflake is only needed if you want to execute drift checks against live data.

## Install

In Claude Code:

```text
/plugin marketplace add Anandkarthick/data-agent-demo
/plugin install finance-data@data-agent-demo
```

Then invoke a skill:

```text
/finance-data:data-agent
/finance-data:evals
```

Or ask naturally — the skill descriptions auto-trigger on phrases like "how many filings", "CIK", "XBRL facts", or "run evals".

## How it works

```
User question
    ↓
dictionary-index.yaml        ← match aliases / keywords → entry id
    ↓
data-dictionary.yaml         ← definition, gotchas, SQL patterns
    ↓
domain-mapping.md            ← route to semantic model(s)
    ↓
an_*.yaml semantic models    ← grain, keys, measures, use_for / avoid_for
    ↓
SQL + confidence grade       ← validation checklist, answer template
```

### Data model (SEC EDGAR demo)

All tables live in `finance.analytics.*`:

| Semantic model | Grain | Use for |
|----------------|-------|---------|
| `an_dim_companies` | one row per `cik` | Company lookups, issuer counts |
| `an_dim_filings` | one row per `adsh` | Filing counts, form filters, text availability |
| `an_fct_financial_facts` | one row per XBRL fact | Revenue, assets, consolidated USD amounts |

Join keys: `cik` (companies ↔ filings ↔ facts), `adsh` (filings ↔ facts). Full field map in `plugins/finance-data/shared/semantic/semantic-models-translation.md`.

### Hand-authored vs generated

| Artifact | Edit? | Source |
|----------|-------|--------|
| `skills/*/SKILL.md` | Yes | Agent routing and workflows |
| `skills/data-agent/references/query/*` | Yes | SQL dialect, join rules, validation checklist |
| `skills/data-agent/references/confidence/*` | Yes | Confidence grading and answer templates |
| `skills/data-agent/references/topics/*.md` | Yes | Domain playbooks (companies, filings, revenue, …) |
| `shared/dictionary/*.yaml` | No — regenerate | `edgar/semantic_layer` via `generate_all.py` |
| `shared/semantic/models/an_*.yaml` | No — regenerate | `edgar/semantic_layer` via `generate_all.py` |
| `evals/test-queries.yaml` | No — regenerate | Metrics baselines + `generate.config.yaml` |

## Repository layout

```
data-agent-demo/
├── .claude-plugin/
│   └── marketplace.json              ← marketplace manifest
├── plugins/finance-data/
│   ├── .claude-plugin/plugin.json
│   ├── PLUGIN_ARCHITECTURE.md        ← deeper architecture notes
│   ├── shared/
│   │   ├── generate.config.yaml      ← generator source paths + eval anchors
│   │   ├── dictionary/
│   │   │   ├── data-dictionary.yaml
│   │   │   └── dictionary-index.yaml
│   │   └── semantic/
│   │       ├── models/an_*.yaml
│   │       ├── domain-mapping.md
│   │       └── semantic-models-translation.md
│   ├── skills/
│   │   ├── data-agent/
│   │   │   ├── SKILL.md              ← main query router
│   │   │   └── references/
│   │   │       ├── topics/           ← domain playbooks (companies, filings, …)
│   │   │       ├── query/            ← SQL dialect, joins, validation
│   │   │       └── confidence/       ← grading rules + answer templates
│   │   └── evals/SKILL.md            ← drift / regression runner
│   ├── validation/
│   │   ├── generate_all.py
│   │   ├── validate_plugin.py
│   │   └── run_evals.py
│   └── evals/
│       ├── test-queries.yaml
│       └── .env.example
├── DISCLAIMER.md
└── LICENSE
```

## Validate locally

From the repo root:

```bash
cd plugins/finance-data

# Structure checks (no Snowflake needed)
python3 validation/validate_plugin.py

# Print eval SQL without connecting
python3 validation/run_evals.py --dry-run
```

To run live drift checks against Snowflake:

```bash
cp evals/.env.example evals/.env
# fill in SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_TOKEN, etc.

python3 validation/run_evals.py
python3 validation/run_evals.py --id apple_cik_lookup --json
```

See `plugins/finance-data/validation/README.md` and `plugins/finance-data/evals/README.md` for script details.

## Regenerate artifacts (optional)

Only needed when the upstream `edgar/semantic_layer` changes. Clone the edgar repo as a sibling:

```
sandbox/
├── data-agent-demo/          ← this repo
└── edgar/
    └── semantic_layer/       ← source of truth
```

Then:

```bash
cd plugins/finance-data
python3 validation/generate_all.py
python3 validation/validate_plugin.py
```

Generator config: `plugins/finance-data/shared/generate.config.yaml`.

## Customize for your own domain

This repo is a **pattern**, not a product. To adapt it:

1. **Replace semantic models** — add your table contracts under `shared/semantic/models/` (or point `generate.config.yaml` at your MetricFlow / dbt semantic layer).
2. **Replace the dictionary** — define your entities, metrics, concepts, and aliases in `data-dictionary.yaml`; regenerate `dictionary-index.yaml`.
3. **Update domain routing** — edit `domain-mapping.md` and join paths in `semantic-models-translation.md`.
4. **Edit SKILL.md** — adjust trigger phrases, safety boundaries, and the query workflow for your stack.
5. **Add eval baselines** — define anchor queries in `generate.config.yaml` → `eval.extra_queries` and run `run_evals.py` against your warehouse.
6. **Add topic briefs** — domain playbooks under `references/topics/` (see `companies.md`, `filings.md`, `revenue.md` for examples).

Architecture deep-dive: [plugins/finance-data/PLUGIN_ARCHITECTURE.md](plugins/finance-data/PLUGIN_ARCHITECTURE.md).

## Safety boundaries

The data-agent skill enforces:

- Use entity keys (`cik`, `adsh`) — not display names — for joins and filters
- `count(distinct <grain_key>)` — never `count(*)`
- Apply `consolidated_reporting` and `primary_reporting_period` concepts for financial facts
- Grade every answer with a confidence badge (A–F)
- Block data extracts below grade B

## License

[MIT](LICENSE)
