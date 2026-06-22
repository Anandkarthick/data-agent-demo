#!/usr/bin/env python3
"""
Generate all plugin artifacts from edgar semantic_layer source.
Nothing in shared/dictionary or shared/semantic/models should be hand-edited.

Usage:
  python validation/generate_all.py
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PLUGIN_ROOT / "shared" / "generate.config.yaml"
GENERATED_HEADER = "# GENERATED — do not edit. Run: python validation/generate_all.py\n"


def load_config() -> dict:
    return yaml.safe_load(CONFIG_PATH.read_text())


def load_metricflow_models(src_dir: Path, glob_pattern: str) -> list[dict]:
    models = []
    for path in sorted(src_dir.glob(glob_pattern)):
        data = yaml.safe_load(path.read_text()) or {}
        for sm in data.get("semantic_models") or []:
            sm["_source_file"] = path.name
            models.append(sm)
    return models


def load_metrics(src_dir: Path, rel_path: str) -> list[dict]:
    path = src_dir / rel_path
    if not path.exists():
        return []
    data = yaml.safe_load(path.read_text()) or {}
    return data.get("metrics") or []


def infer_use_for(sm: dict) -> list[str]:
    desc = (sm.get("description") or "").lower()
    hints = []
    if "look up" in desc or "catalog" in desc:
        hints.append("Lookup and browse")
    if "filing" in sm.get("name", ""):
        hints.append("Filing catalog and submission metadata")
    if "companies" in sm.get("name", ""):
        hints.append("Company master and filters")
    if "financial" in sm.get("name", "") or "fact" in sm.get("name", ""):
        hints.append("Financial amounts and XBRL facts")
    return hints or ["General queries on this table"]


def infer_avoid_for(sm: dict) -> list[str]:
    name = sm.get("name", "")
    if "companies" in name:
        return ["Financial amounts — use an_fct_financial_facts or metrics tables"]
    if "filings" in name and "fct" not in name:
        return ["Row-level XBRL facts — use an_fct_financial_facts"]
    if "financial" in name:
        return ["Pre-pivoted KPI dashboards — consider finance.metrics.mtr_* tables"]
    return []


def build_plugin_semantic_model(sm: dict, metrics: list[dict], domains_map: dict) -> dict:
    meta = (sm.get("config") or {}).get("meta") or {}
    name = sm["name"]
    primary_entity = next((e for e in sm.get("entities") or [] if e.get("type") == "primary"), None)
    if not primary_entity:
        pe_name = sm.get("primary_entity")
        primary_entity = next((e for e in sm.get("entities") or [] if e.get("name") == pe_name), None)

    model_metrics = []
    for m in metrics:
        mmeta = (m.get("config") or {}).get("meta") or {}
        if mmeta.get("semantic_model") == name:
            model_metrics.append({
                "name": m["name"],
                "type": m.get("type", "simple"),
                "label": m.get("label"),
                "measure": (m.get("type_params") or {}).get("measure"),
                "filter": m.get("filter"),
            })

    join_keys = []
    for e in sm.get("entities") or []:
        refs = (e.get("meta") or {}).get("references_qualified_table")
        if refs:
            join_keys.append({
                "entity": e["name"],
                "key": e.get("expr"),
                "references_qualified_table": refs,
            })

    return {
        "name": name,
        "description": (sm.get("description") or "").strip(),
        "source_table": meta.get("qualified_table"),
        "grain": meta.get("grain"),
        "primary_key": primary_entity.get("expr") if primary_entity else None,
        "domains": domains_map.get(name, ["general"]),
        "use_for": infer_use_for(sm),
        "avoid_for": infer_avoid_for(sm),
        "entities": sm.get("entities") or [],
        "dimensions": sm.get("dimensions") or [],
        "measures": sm.get("measures") or [],
        "metrics": model_metrics,
        "caveats": _extract_caveats(sm),
        "join_keys": join_keys,
        "meta": meta,
    }


def _extract_caveats(sm: dict) -> list[str]:
    caveats = []
    for m in sm.get("measures") or []:
        if m.get("agg") == "count":
            caveats.append(f"Measure {m.get('name')}: prefer count_distinct, never count(*)")
    grain = ((sm.get("config") or {}).get("meta") or {}).get("grain", "")
    if grain:
        caveats.append(f"Grain: {grain}")
    return caveats


def write_semantic_models(models: list[dict], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.yaml"):
        old.unlink()
    for old in out_dir.glob("sem__*.yaml"):
        old.unlink()
    for model in models:
        path = out_dir / f"{model['name']}.yaml"
        content = GENERATED_HEADER + yaml.dump(model, sort_keys=False, allow_unicode=True)
        path.write_text(content)


def generate_entity_entries(models: list[dict]) -> dict[str, dict]:
    entries = {}
    entity_aliases = (load_config().get("entity_aliases") or {})
    for sm in models:
        meta = sm.get("meta") or {}
        for e in sm.get("entities") or []:
            if e.get("type") != "primary":
                continue
            eid = e["name"]
            if eid in entries:
                continue
            aliases = list(entity_aliases.get(eid, []))
            label = e.get("label", "")
            if label and label.lower() not in aliases:
                aliases.insert(0, label.lower())
            entries[eid] = {
                "type": "entity",
                "category": (sm.get("domains") or ["general"])[0],
                "definition": (e.get("description") or "").strip(),
                "aliases": aliases,
                "primary_table": meta.get("qualified_table"),
                "primary_key": e.get("expr"),
                "semantic_models": [sm["name"]],
                "gotchas": [
                    f"Identifier is {e.get('expr')} — not display name columns.",
                    f"Grain: {meta.get('grain')}",
                ],
                "related": [],
            }
    # link related entities
    for sm in models:
        for e in sm.get("entities") or []:
            if e.get("type") == "foreign":
                ref = (e.get("meta") or {}).get("references_entity")
                if ref and ref in entries:
                    for fk_model in sm.get("entities", []):
                        pass
                    entries[ref]["related"] = list(set(entries[ref].get("related", []) + [e["name"]]))
    return entries


def generate_metric_entries(metrics: list[dict], models: list[dict]) -> dict[str, dict]:
    entries = {}
    templates = (load_config().get("metric_alias_templates") or {})
    model_by_name = {m["name"]: m for m in models}

    for m in metrics:
        mid = m["name"]
        mmeta = (m.get("config") or {}).get("meta") or {}
        sm_name = mmeta.get("semantic_model")
        sm = model_by_name.get(sm_name, {})
        sm_meta = sm.get("meta") or {}

        aliases = list(templates.get(mid, []))
        label = m.get("label", "")
        if label:
            aliases.insert(0, label.lower())

        gotchas = []
        if mmeta.get("warning"):
            gotchas.append(mmeta["warning"])
        gotchas.append("Use count(distinct <key>) for counts — never count(*).")

        entries[mid] = {
            "type": "metric",
            "category": (sm.get("domains") or ["general"])[0],
            "definition": (m.get("description") or "").strip(),
            "aliases": aliases,
            "primary_table": mmeta.get("qualified_table") or sm.get("source_table"),
            "default_variant": "default",
            "semantic_models": [sm_name] if sm_name else [],
            "gotchas": gotchas,
            "related": [],
        }
        if m.get("filter"):
            entries[mid]["variants"] = [{"name": "default", "filter": m["filter"]}]
    return entries


def generate_status_entries(models: list[dict]) -> dict[str, dict]:
    entries = {}
    status_dims = {
        "has_filing_text": {
            "category": "document_coverage",
            "definition": "Whether full EDGAR narrative document text is loaded in the demo corpus.",
            "aliases": ["has text", "document loaded", "narrative available"],
            "states": [
                {"value": True, "label": "has_text", "meaning": "Full document text available."},
                {"value": False, "label": "no_text", "meaning": "Structured XBRL only in demo."},
            ],
        },
        "is_consolidated": {
            "category": "financial_reporting",
            "definition": "Whether a financial fact is a company-wide consolidated total.",
            "aliases": ["consolidated", "company total", "headline"],
            "states": [
                {"value": True, "label": "consolidated", "meaning": "Company-wide total."},
                {"value": False, "label": "segmented", "meaning": "Segment or subsidiary breakdown."},
            ],
        },
        "is_well_known_seasoned_issuer": {
            "category": "regulatory_reporting",
            "definition": "SEC Well-Known Seasoned Issuer status.",
            "aliases": ["wksi", "seasoned issuer"],
            "states": [
                {"value": True, "label": "wksi", "meaning": "Qualifies as WKSI."},
                {"value": False, "label": "not_wksi", "meaning": "Does not qualify as WKSI."},
            ],
        },
    }
    for sm in models:
        meta = sm.get("meta") or {}
        for dim in sm.get("dimensions") or []:
            dname = dim["name"]
            if dname not in status_dims:
                continue
            cfg = status_dims[dname]
            entries[dname] = {
                "type": "status",
                "category": cfg["category"],
                "definition": cfg["definition"],
                "aliases": cfg["aliases"],
                "primary_table": meta.get("qualified_table"),
                "states": cfg["states"],
                "semantic_models": [sm["name"]],
                "gotchas": [f"Filter column: {dname}"],
            }
    return entries


def generate_concept_entries(models: list[dict]) -> dict[str, dict]:
    entries = {}
    facts = next((m for m in models if "financial_facts" in m.get("name", "")), None)
    if not facts:
        return entries

    meta = facts.get("meta") or {}
    qt = meta.get("qualified_table")

    dim_names = {d["name"] for d in facts.get("dimensions") or []}

    if "is_consolidated" in dim_names:
        entries["consolidated_reporting"] = {
            "type": "concept",
            "category": "financial_reporting",
            "definition": "Filter to company-wide totals without segment breakdown. Use is_consolidated = true.",
            "aliases": ["consolidated", "company total", "headline metrics", "no segments"],
            "primary_table": qt,
            "semantic_models": [facts["name"]],
            "sql_patterns": [{"description": "Consolidated filter", "sql": "WHERE is_consolidated = true"}],
            "gotchas": ["Omitting this filter double-counts segment rows."],
            "related": ["is_consolidated"],
        }

    if "filing_period_end_date" in dim_names:
        entries["primary_reporting_period"] = {
            "type": "concept",
            "category": "financial_reporting",
            "definition": "Match fact period to filing primary period — excludes comparative prior-year columns in same 10-K.",
            "aliases": ["primary period", "current period", "non-comparative", "report period"],
            "primary_table": qt,
            "semantic_models": [facts["name"]],
            "sql_patterns": [{"description": "Primary period filter", "sql": "WHERE period_end_date = filing_period_end_date"}],
            "gotchas": ["Without this, one 10-K returns multiple fiscal years of facts."],
            "related": ["financial_fact"],
        }

    if any(m.get("name") == "an_dim_companies" for m in models):
        entries["fiscal_vs_calendar_year"] = {
            "type": "concept",
            "category": "corporate_registry",
            "definition": "Companies use custom fiscal year ends. fiscal_year label may differ from calendar year of period_end_date.",
            "aliases": ["fiscal year", "fiscal calendar", "reporting year"],
            "primary_table": "finance.analytics.an_dim_filings",
            "semantic_models": ["an_dim_filings", "an_fct_financial_facts"],
            "gotchas": ["Apple fiscal_year 2024 ends in September, not December."],
        }

    entries["xbrl_tag_resolution"] = {
        "type": "concept",
        "category": "data_interpretation",
        "definition": "Map human financial terms to XBRL tag codes using tag and tag_label columns.",
        "aliases": ["tag lookup", "gaap tag", "concept mapping", "xbrl concept"],
        "primary_table": qt,
        "semantic_models": [facts["name"]],
        "sql_patterns": [{
            "description": "Find tag by label",
            "sql": "SELECT DISTINCT tag, tag_label FROM finance.analytics.an_fct_financial_facts WHERE tag_label ILIKE '%revenue%'",
        }],
        "gotchas": ["Multiple tags can mean revenue — check tag column."],
    }

    return entries


def generate_dictionary_index(entries: dict[str, dict]) -> dict:
    """Full routing index: keywords, aliases, domains — generated from dictionary."""
    index_rows = []
    alias_map = {}

    for eid, entry in entries.items():
        category = entry.get("category", "general")
        etype = entry.get("type")
        domains = entry.get("semantic_models", [])

        terms = set()
        terms.add(eid)
        terms.add(eid.replace("_", " "))
        for a in entry.get("aliases") or []:
            terms.add(str(a).lower())

        # keywords from definition (significant words)
        defn = entry.get("definition") or ""
        for word in re.findall(r"[a-zA-Z]{4,}", defn.lower()):
            if word not in {"that", "this", "with", "from", "when", "each", "uses", "use", "true", "false"}:
                terms.add(word)

        for term in sorted(terms):
            index_rows.append({
                "term": term,
                "entry_id": eid,
                "type": etype,
                "category": category,
                "domains": domains,
            })
            if term not in alias_map or len(term) > len(alias_map.get(term, "")):
                alias_map[term] = eid

    return {
        "version": "1.0",
        "_generated_from": "data-dictionary.yaml",
        "description": "Keyword and alias router — maps user language to dictionary entry ids.",
        "index": index_rows,
        "aliases": dict(sorted(alias_map.items())),
    }


def write_dictionary(entries: dict[str, dict], path: Path) -> None:
    doc = {
        "version": "1.0",
        "_generated": True,
        "schema": {
            "types": ["entity", "metric", "concept", "status"],
            "entry_fields": [
                "type", "category", "definition", "aliases", "primary_table",
                "primary_key", "default_variant", "variants", "states",
                "semantic_models", "sql_patterns", "gotchas", "related",
            ],
        },
        "entries": entries,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(GENERATED_HEADER + yaml.dump(doc, sort_keys=False, allow_unicode=True))


def write_dictionary_index(index: dict, path: Path) -> None:
    path.write_text(GENERATED_HEADER + yaml.dump(index, sort_keys=False, allow_unicode=True))


def generate_domain_mapping(models: list[dict], path: Path) -> None:
    lines = [
        GENERATED_HEADER.strip(),
        "",
        "# Domain → semantic model routing",
        "",
        "| Domain | Models |",
        "|--------|--------|",
    ]
    domain_models: dict[str, list[str]] = {}
    for m in models:
        for d in m.get("domains") or []:
            domain_models.setdefault(d, []).append(m["name"])
    for domain, names in sorted(domain_models.items()):
        lines.append(f"| {domain} | {', '.join(names)} |")
    path.write_text("\n".join(lines) + "\n")


def generate_translation(models: list[dict], path: Path) -> None:
    lines = [
        GENERATED_HEADER.strip(),
        "",
        "# Semantic field → SQL field translation",
        "",
        "| Model | Semantic field | SQL table | SQL column |",
        "|-------|----------------|-----------|------------|",
    ]
    for m in models:
        table = m.get("source_table", "")
        for d in m.get("dimensions") or []:
            lines.append(f"| {m['name']} | {d.get('name')} | {table} | {d.get('expr', d.get('name'))} |")
    lines.extend(["", "## Join paths", ""])
    for m in models:
        for jk in m.get("join_keys") or []:
            lines.append(f"- `{m['name']}.{jk.get('key')}` → `{jk.get('references_qualified_table')}`")
    path.write_text("\n".join(lines) + "\n")


def _metric_measure_sql(metric: dict, plugin_models: list[dict]) -> str | None:
    """Build drift-check SQL for a count/sum metric from semantic model measures."""
    mmeta = (metric.get("config") or {}).get("meta") or {}
    sm_name = mmeta.get("semantic_model")
    sm = next((m for m in plugin_models if m["name"] == sm_name), None)
    if not sm:
        return None
    table = sm.get("source_table")
    measure_name = (metric.get("type_params") or {}).get("measure")
    measure = next((x for x in (sm.get("measures") or []) if x.get("name") == measure_name), None)
    if not measure:
        return None

    agg = measure.get("agg", "")
    expr = measure.get("expr", "")
    filt = metric.get("filter") or ""
    # MetricFlow filter → rough SQL WHERE
    where_parts: list[str] = []
    if "has_filing_text" in filt:
        where_parts.append("has_filing_text = true")
    if "is_consolidated" in filt and "unit_of_measure" in filt:
        where_parts.append("is_consolidated = true AND unit_of_measure = 'USD'")
    where = f"\nWHERE {' AND '.join(where_parts)}" if where_parts else ""

    if agg == "count_distinct":
        return f"SELECT COUNT(DISTINCT {expr}) AS value\nFROM {table}{where}"
    if agg == "sum":
        return f"SELECT SUM({expr}) AS value\nFROM {table}{where}"
    return None


def _ratio_metric_sql(metric: dict, all_metrics: list[dict], plugin_models: list[dict]) -> str | None:
    tparams = metric.get("type_params") or {}
    num = next((m for m in all_metrics if m["name"] == tparams.get("numerator")), None)
    den = next((m for m in all_metrics if m["name"] == tparams.get("denominator")), None)
    if not num or not den:
        return None
    num_sql = _metric_measure_sql(num, plugin_models)
    den_sql = _metric_measure_sql(den, plugin_models)
    if not num_sql or not den_sql:
        return None
    return (
        f"SELECT ({num_sql.replace('SELECT ', '').replace(' AS value', '')}) "
        f"/ NULLIF(({den_sql.replace('SELECT ', '').replace(' AS value', '')}), 0) AS value"
    )


def generate_test_queries(
    metrics: list[dict],
    plugin_models: list[dict],
    cfg: dict,
) -> dict:
    eval_cfg = cfg.get("eval") or {}
    questions = eval_cfg.get("metric_questions") or {}
    queries: list[dict] = []

    for m in metrics:
        mid = m["name"]
        mmeta = (m.get("config") or {}).get("meta") or {}
        sm_name = mmeta.get("semantic_model")
        verified = mmeta.get("verified_total")
        sample = mmeta.get("sample_value_apple_fy2025_revenue")

        if m.get("type") == "ratio":
            sql = _ratio_metric_sql(m, metrics, plugin_models)
            if not sql:
                continue
            # derive baseline from verified totals on numerator/denominator
            num_name = (m.get("type_params") or {}).get("numerator")
            den_name = (m.get("type_params") or {}).get("denominator")
            num_m = next((x for x in metrics if x["name"] == num_name), {})
            den_m = next((x for x in metrics if x["name"] == den_name), {})
            num_v = ((num_m.get("config") or {}).get("meta") or {}).get("verified_total")
            den_v = ((den_m.get("config") or {}).get("meta") or {}).get("verified_total")
            baseline = round(num_v / den_v, 1) if num_v and den_v else None
            expect: dict = {"type": "numeric", "tolerance_pct": 5}
            if baseline is not None:
                expect["value"] = baseline
            else:
                expect["type"] = "numeric_present"
        else:
            sql = _metric_measure_sql(m, plugin_models)
            if not sql:
                continue
            if verified is not None:
                expect = {"type": "exact", "value": verified, "tolerance_pct": 0}
            elif sample is not None:
                expect = {"type": "numeric", "value": sample, "tolerance_pct": 0}
            else:
                expect = {"type": "numeric_present"}

        queries.append({
            "id": mid,
            "kind": "metric_drift",
            "question": questions.get(mid) or m.get("label", mid),
            "dictionary_entry_id": mid,
            "semantic_models": [sm_name] if sm_name else [],
            "sql": sql.strip(),
            "expect": expect,
            "agent_checks": {
                "must_not_use": ["count(*)"],
            },
        })

    for extra in eval_cfg.get("extra_queries") or []:
        queries.append(extra)

    return {
        "version": "1.0",
        "_generated": True,
        "_generated_from": "edgar semantic_layer metrics + eval.extra_queries",
        "description": "Drift-check queries for SEC EDGAR demo data. Run via validation/run_evals.py or /finance-data:evals.",
        "queries": queries,
    }


def write_test_queries(doc: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(GENERATED_HEADER + yaml.dump(doc, sort_keys=False, allow_unicode=True))


def main() -> None:
    cfg = load_config()
    src = Path(cfg["source"]["semantic_layer_dir"])
    if not src.is_absolute():
        src = (PLUGIN_ROOT / src).resolve()
    out_models = PLUGIN_ROOT / cfg["output"]["semantic_models_dir"]

    mf_models = load_metricflow_models(src, cfg["source"]["semantic_models_glob"])
    metrics = load_metrics(src, cfg["source"]["metrics_file"])
    domains_map = cfg.get("domain_inference") or {}

    plugin_models = [
        build_plugin_semantic_model(sm, metrics, domains_map) for sm in mf_models
    ]
    write_semantic_models(plugin_models, out_models)

    entries = {}
    entries.update(generate_entity_entries(plugin_models))
    entries.update(generate_metric_entries(metrics, plugin_models))
    entries.update(generate_status_entries(plugin_models))
    entries.update(generate_concept_entries(plugin_models))

    dict_path = PLUGIN_ROOT / cfg["output"]["dictionary_file"]
    write_dictionary(entries, dict_path)

    index = generate_dictionary_index(entries)
    write_dictionary_index(index, PLUGIN_ROOT / cfg["output"]["dictionary_index_file"])

    generate_domain_mapping(plugin_models, PLUGIN_ROOT / cfg["output"]["domain_mapping_file"])
    generate_translation(plugin_models, PLUGIN_ROOT / cfg["output"]["translation_file"])

    test_queries = generate_test_queries(metrics, plugin_models, cfg)
    test_path = PLUGIN_ROOT / cfg["output"]["test_queries_file"]
    write_test_queries(test_queries, test_path)

    # regenerate downstream catalogs
    import generate_catalogs
    generate_catalogs.main()

    print(f"Generated {len(plugin_models)} semantic models")
    print(f"Generated {len(entries)} dictionary entries")
    print(f"Generated {len(index['index'])} index terms")
    print(f"Generated {len(index['aliases'])} alias mappings")
    print(f"Generated {len(test_queries['queries'])} eval test queries")


if __name__ == "__main__":
    main()
