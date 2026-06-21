# data-agent-demo

> **Educational and demonstration purposes only.** See [DISCLAIMER.md](DISCLAIMER.md).

Claude Code **plugin marketplace** with sample skills for exploring SEC EDGAR financial data in Snowflake. Intended for learning how data agents can query structured XBRL facts and filing documents — not for production analytics or investment decisions.

## Structure

```
data-agent-demo/
├── .claude-plugin/
│   └── marketplace.json          ← required for /plugin marketplace add
├── DISCLAIMER.md
├── LICENSE
└── plugins/
    └── sec-edgar/
        ├── .claude-plugin/
        │   └── plugin.json
        └── skills/
            ├── sec-edgar-data-model/   # table/layer reference
            ├── sec-edgar-query/        # sample SQL patterns
            └── sec-edgar-dbt/          # dbt demo workflow
```

## Install in Claude Code

After pushing to GitHub (replace `<owner>` with your GitHub username or org):

```text
/plugin marketplace add <owner>/data-agent-demo
/plugin install sec-edgar@data-agent-demo
```

Local development:

```text
/plugin marketplace add /path/to/data-agent-demo
/plugin install sec-edgar@data-agent-demo
```

Validate:

```text
/plugin validate .
```

## Skills

| Skill | Purpose |
|-------|---------|
| `sec-edgar-data-model` | Demo table/layer reference, join keys, NUM gotchas |
| `sec-edgar-query` | Sample SQL for companies, KPIs, filings |
| `sec-edgar-dbt` | Demo dbt tags, run commands, PAT auth |

Invoke (namespaced by plugin):

```text
/sec-edgar:sec-edgar-query
```

## Demo Snowflake layout

These skills assume a sample `finance` database:

- Schemas: `raw_sec`, `raw_filings`, `refined`, `analytics`, `metrics`
- Data: public SEC EDGAR sources, loaded for a **limited quarter/filing subset**

## License

[MIT](LICENSE) — permissive open source. Safe for public GitHub repos and forks.

## Adding skills

1. Create `plugins/sec-edgar/skills/<skill-name>/SKILL.md` with YAML frontmatter (`name`, `description`)
2. Keep content clearly labeled as educational/demo
3. Bump `version` in `plugins/sec-edgar/.claude-plugin/plugin.json`
4. Bump marketplace `metadata.version` in `.claude-plugin/marketplace.json`
5. Push — users run `/plugin marketplace update`
