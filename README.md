# data-agent-demo

> **Educational template only.** See [DISCLAIMER.md](DISCLAIMER.md).

Claude Code plugin marketplace with a **reusable data agent skeleton** — separates business knowledge (dictionary, semantic models) from execution (SKILL.md, query rules, validation).

## Install

```text
/plugin marketplace add <owner>/data-agent-demo
/plugin install finance-data@data-agent-demo
/finance-data:data-agent    # ad-hoc questions
/finance-data:evals         # drift checks
```

## Plugin tree (`finance-data`)

```
finance-data/
├── PLUGIN_ARCHITECTURE.md
├── shared/
│   ├── dictionary/
│   │   ├── data-dictionary.yaml      # full business definitions
│   │   └── dictionary-index.yaml   # alias → id router
│   └── semantic/
│       ├── models/sem__*.yaml        # table contracts
│       ├── domain-mapping.md
│       └── semantic-models-translation.md
├── skills/
│   ├── data-agent/SKILL.md           # ad-hoc query routing
│   └── evals/SKILL.md                # drift / regression runner
├── validation/
│   ├── generate_all.py
│   ├── run_evals.py
│   └── validate_plugin.py
└── evals/
    └── test-queries.yaml       # GENERATED drift checks
```

## Layers

| Layer | Purpose |
|-------|---------|
| **SKILL.md** | Routing, workflow, safety, when to trigger |
| **Dictionary** | What terms mean, aliases, gotchas, default variants |
| **Semantic models** | Grain, keys, measures, use_for / avoid_for |
| **Topics** | Domain playbooks (activation, retention, revenue, …) |
| **Query refs** | SQL dialect, joins, validation checklist |
| **Evals** | Generated test queries + Snowflake drift runner |

## Validate

```bash
cd plugins/finance-data
python validation/generate_all.py
python validation/validate_plugin.py
python validation/run_evals.py --dry-run
```

## Skills

| Invoke | Purpose |
|--------|---------|
| `/finance-data:data-agent` | Answer analytics questions, write SQL |
| `/finance-data:evals` | Run test queries, detect data drift |

## Customize for your domain

Replace `analytics.example_*` tables and dictionary entries with your data. SEC EDGAR content lives in the separate `edgar` repo `semantic_layer/` — copy into `shared/` when ready.

## License

[MIT](LICENSE)
