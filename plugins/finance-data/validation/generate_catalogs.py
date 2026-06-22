#!/usr/bin/env python3
"""Generate catalog files from semantic YAML. Called by generate_all.py."""

from __future__ import annotations

from pathlib import Path

import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = PLUGIN_ROOT / "shared" / "semantic" / "models"
CATALOG_MD = PLUGIN_ROOT / "skills" / "data-agent" / "references" / "catalog" / "semantic-model-catalog.md"
METRICS_YAML = PLUGIN_ROOT / "skills" / "data-agent" / "references" / "catalogs" / "metrics-index.yaml"
HEADER = "<!-- GENERATED — do not edit. Run: python validation/generate_all.py -->\n"


def main() -> None:
    models = []
    metrics = []
    for path in sorted(MODELS_DIR.glob("*.yaml")):
        if path.name == "generate.config.yaml":
            continue
        data = yaml.safe_load(path.read_text()) or {}
        if not data.get("name"):
            continue
        models.append(data)
        for m in data.get("metrics") or []:
            measure_name = m.get("measure")
            measure = next((x for x in (data.get("measures") or []) if x.get("name") == measure_name), {})
            metrics.append({
                "name": m.get("name"),
                "semantic_model": data.get("name"),
                "measure": measure_name,
                "agg": measure.get("agg"),
                "expr": measure.get("expr"),
                "qualified_table": data.get("source_table"),
            })

    lines = [
        "# Semantic model catalog",
        HEADER.strip(),
        "",
        "| Model | Source table | Grain | Domains |",
        "|-------|--------------|-------|---------|",
    ]
    for m in models:
        domains = ", ".join(m.get("domains") or [])
        lines.append(f"| {m.get('name')} | {m.get('source_table')} | {m.get('grain')} | {domains} |")
    lines.append("")
    CATALOG_MD.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_MD.write_text("\n".join(lines) + "\n")

    METRICS_YAML.parent.mkdir(parents=True, exist_ok=True)
    METRICS_YAML.write_text(yaml.dump({"version": "1.0", "_generated": True, "metrics": metrics}, sort_keys=False))

    print(f"Wrote {CATALOG_MD}")
    print(f"Wrote {METRICS_YAML}")


if __name__ == "__main__":
    main()
