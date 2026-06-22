#!/usr/bin/env python3
"""Validate plugin structure: YAML parsing, required fields, cross-references."""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("pip install pyyaml")
    sys.exit(1)

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []
WARNINGS: list[str] = []

REQUIRED_SEMANTIC = ["name", "description", "source_table", "grain", "primary_key", "domains"]
REQUIRED_DICT_ENTRY = ["type", "category", "definition"]
REQUIRED_TEST_QUERY = ["id", "kind", "question", "sql", "expect"]


def load_yaml(path: Path) -> dict:
    with path.open() as f:
        return yaml.safe_load(f) or {}


def err(msg: str) -> None:
    ERRORS.append(msg)


def warn(msg: str) -> None:
    WARNINGS.append(msg)


def validate_manifest() -> None:
    manifest = PLUGIN_ROOT / ".claude-plugin" / "plugin.json"
    if not manifest.exists():
        err(f"Missing {manifest}")
        return
    try:
        json.loads(manifest.read_text())
    except json.JSONDecodeError as e:
        err(f"Invalid plugin.json: {e}")


def validate_skill_frontmatter() -> None:
    for skill_name in ("data-agent", "evals"):
        skill = PLUGIN_ROOT / "skills" / skill_name / "SKILL.md"
        if not skill.exists():
            err(f"Missing skill {skill}")
            continue
        text = skill.read_text()
        if not text.startswith("---"):
            err(f"{skill_name}/SKILL.md missing YAML frontmatter")
        if "name:" not in text.split("---")[1]:
            err(f"{skill_name}/SKILL.md frontmatter missing name:")


def validate_semantic_models() -> dict[str, dict]:
    models_dir = PLUGIN_ROOT / "shared" / "semantic" / "models"
    models: dict[str, dict] = {}
    for path in sorted(models_dir.glob("*.yaml")):
        if path.name.startswith("generate"):
            continue
        try:
            data = load_yaml(path)
        except yaml.YAMLError as e:
            err(f"YAML parse error {path}: {e}")
            continue
        if not data.get("name"):
            continue
        if data.get("_generated") is False:
            warn(f"{path.name}: not marked as generated")
        models[data["name"]] = data
        for field in REQUIRED_SEMANTIC:
            if field not in data:
                err(f"{path.name}: missing required field '{field}'")
        measures = data.get("measures") or []
        for m in measures:
            agg = m.get("agg", "")
            if agg == "count":
                err(f"{path.name}: measure {m.get('name')} uses count — must use count_distinct")
            if agg.startswith("count") and not m.get("expr"):
                err(f"{path.name}: count measure missing expr")
    return models


def validate_dictionary(models: dict[str, dict]) -> None:
    dict_path = PLUGIN_ROOT / "shared" / "dictionary" / "data-dictionary.yaml"
    index_path = PLUGIN_ROOT / "shared" / "dictionary" / "dictionary-index.yaml"
    if not dict_path.exists():
        err("Missing data-dictionary.yaml")
        return
    data = load_yaml(dict_path)
    raw_entries = data.get("entries") or {}
    if not data.get("_generated"):
        warn("data-dictionary.yaml should be generated (missing _generated flag)")
    if isinstance(raw_entries, list):
        entry_map = {e["id"]: e for e in raw_entries if "id" in e}
    else:
        entry_map = {k: {"id": k, **v} for k, v in raw_entries.items() if isinstance(v, dict)}

    for eid, entry in entry_map.items():
        for field in REQUIRED_DICT_ENTRY:
            if field not in entry:
                err(f"Dictionary entry '{eid}': missing '{field}'")
        if not entry.get("gotchas") and entry.get("type") == "metric":
            warn(f"Dictionary entry '{eid}': metrics should have gotchas")
        for sm in entry.get("semantic_models") or []:
            if sm not in models:
                err(f"Dictionary '{eid}' references unknown semantic model '{sm}'")

    if index_path.exists():
        index = load_yaml(index_path)
        if not index.get("_generated_from") and not index.get("_generated"):
            warn("dictionary-index.yaml should be generated (missing _generated_from)")
        alias_source = index.get("aliases") or {}
        for alias, target in alias_source.items():
            if target not in entry_map:
                err(f"dictionary-index: alias '{alias}' → unknown entry '{target}'")

    return entry_map


def validate_test_queries(models: dict[str, dict], entry_map: dict) -> None:
    path = PLUGIN_ROOT / "evals" / "test-queries.yaml"
    if not path.exists():
        err("Missing evals/test-queries.yaml (run generate_all.py)")
        return
    data = load_yaml(path)
    if not data.get("_generated"):
        warn("test-queries.yaml should be generated (missing _generated flag)")
    seen: set[str] = set()
    for q in data.get("queries") or []:
        qid = q.get("id")
        if not qid:
            err("test-queries: query missing id")
            continue
        if qid in seen:
            err(f"test-queries: duplicate id '{qid}'")
        seen.add(qid)
        for field in REQUIRED_TEST_QUERY:
            if field not in q:
                err(f"test-queries '{qid}': missing '{field}'")
        for sm in q.get("semantic_models") or []:
            if sm not in models:
                err(f"test-queries '{qid}': unknown semantic model '{sm}'")
        entry_id = q.get("dictionary_entry_id")
        if entry_id and entry_id not in entry_map:
            err(f"test-queries '{qid}': unknown dictionary entry '{entry_id}'")


def validate_metrics_index(models: dict[str, dict]) -> None:
    index_path = PLUGIN_ROOT / "skills" / "data-agent" / "references" / "catalogs" / "metrics-index.yaml"
    if not index_path.exists():
        warn("Missing metrics-index.yaml (run generate_catalogs.py)")
        return
    index = load_yaml(index_path)
    indexed = {m["name"] for m in index.get("metrics", []) if "name" in m}
    for name, model in models.items():
        for m in model.get("metrics") or []:
            if m.get("name") and m["name"] not in indexed:
                warn(f"Metric '{m['name']}' in {name} not in metrics-index.yaml")


def main() -> int:
    print(f"Validating plugin at {PLUGIN_ROOT}\n")
    validate_manifest()
    validate_skill_frontmatter()
    models = validate_semantic_models()
    entry_map = validate_dictionary(models)
    validate_test_queries(models, entry_map)
    validate_metrics_index(models)

    for w in WARNINGS:
        print(f"WARN: {w}")
    for e in ERRORS:
        print(f"ERROR: {e}")

    print(f"\n{len(ERRORS)} error(s), {len(WARNINGS)} warning(s)")
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
