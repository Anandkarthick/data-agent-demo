# Data agent plugin — architecture

Reusable skeleton separating **business knowledge** (dictionary, semantic models) from **execution** (SKILL.md, query guidance, validation).

## Layer model

```
┌─────────────────────────────────────────────────────────────┐
│  skills/data-agent/SKILL.md          ← execution / routing   │
├─────────────────────────────────────────────────────────────┤
│  shared/dictionary/                  ← business glossary    │
│  shared/semantic/models/             ← table grain & fields │
├─────────────────────────────────────────────────────────────┤
│  skills/data-agent/references/       ← mapping & playbooks  │
│    catalog/  topics/  query/                                │
├─────────────────────────────────────────────────────────────┤
│  validation/                         ← structure checks     │
└─────────────────────────────────────────────────────────────┘
```

## Hand-authored vs generated

| File | Authorship |
|------|------------|
| `shared/dictionary/data-dictionary.yaml` | **Generated** from semantic layer |
| `shared/dictionary/dictionary-index.yaml` | **Generated** from data-dictionary |
| `shared/semantic/models/an_*.yaml` | **Generated** from edgar semantic_layer |
| `evals/test-queries.yaml` | **Generated** from metrics + eval config |
| `skills/.../catalogs/metrics-index.yaml` | **Generated** |
| `skills/.../catalog/semantic-model-catalog.md` | **Generated** |
| `skills/evals/SKILL.md` | Hand-authored (runner workflow) |
| Topic briefs (`references/topics/*.md`) | Hand-authored domain playbooks |

## Adding a new domain (checklist)

1. Add semantic model source in your upstream semantic layer (or hand-author `shared/semantic/models/an_<entity>.yaml` for a fork)
2. Add dictionary entries + aliases (via source layer or `generate.config.yaml` entity/metric aliases)
3. Regenerate `dictionary-index.yaml` with `validation/generate_all.py`
4. Add domain row in `shared/semantic/domain-mapping.md`
5. Add topic brief in `references/topics/<domain>.md`
6. Regenerate all artifacts (`validation/generate_all.py`)
7. Run `validation/validate_plugin.py`
8. Run `validation/run_evals.py` to confirm data baselines
