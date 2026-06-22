#!/usr/bin/env python3
"""
Run eval test queries against Snowflake to detect data drift.

Usage:
  python validation/run_evals.py              # run all queries
  python validation/run_evals.py --dry-run      # print SQL only
  python validation/run_evals.py --id company_count
  python validation/run_evals.py --json

Loads Snowflake credentials from (first found):
  evals/.env, ../../edgar/extract/.env, ../../edgar/ingestion/.env
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("pip install pyyaml", file=sys.stderr)
    sys.exit(1)

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
TEST_QUERIES = PLUGIN_ROOT / "evals" / "test-queries.yaml"

ENV_CANDIDATES = [
    PLUGIN_ROOT / "evals" / ".env",
    PLUGIN_ROOT.parent.parent / "edgar" / "extract" / ".env",
    PLUGIN_ROOT.parent.parent / "edgar" / "ingestion" / ".env",
]


def load_dotenv() -> None:
    for path in ENV_CANDIDATES:
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val
        return


def load_test_queries() -> dict:
    if not TEST_QUERIES.exists():
        print(f"Missing {TEST_QUERIES}. Run: python validation/generate_all.py", file=sys.stderr)
        sys.exit(1)
    return yaml.safe_load(TEST_QUERIES.read_text()) or {}


def connect():
    import snowflake.connector

    account = os.environ.get("SNOWFLAKE_ACCOUNT")
    user = os.environ.get("SNOWFLAKE_USER")
    if not account or not user:
        return None

    kwargs: dict[str, Any] = {
        "account": account,
        "user": user,
        "warehouse": os.environ.get("SNOWFLAKE_WAREHOUSE"),
        "database": os.environ.get("SNOWFLAKE_DATABASE", "finance"),
        "role": os.environ.get("SNOWFLAKE_ROLE") or None,
    }
    if os.environ.get("SNOWFLAKE_TOKEN"):
        kwargs["password"] = os.environ["SNOWFLAKE_TOKEN"]
    elif os.environ.get("SNOWFLAKE_PASSWORD"):
        kwargs["password"] = os.environ["SNOWFLAKE_PASSWORD"]
    else:
        return None

    return snowflake.connector.connect(**{k: v for k, v in kwargs.items() if v is not None})


def fetch_scalar(conn, sql: str) -> Any:
    cur = conn.cursor()
    try:
        cur.execute(sql)
        row = cur.fetchone()
        if not row:
            return None
        return row[0]
    finally:
        cur.close()


def within_tolerance(actual: float, expected: float, tolerance_pct: float) -> bool:
    if expected == 0:
        return actual == 0
    delta = abs(actual - expected) / abs(expected) * 100
    return delta <= tolerance_pct


def check_expect(actual: Any, expect: dict) -> tuple[bool, str]:
    etype = expect.get("type", "exact")
    tolerance = float(expect.get("tolerance_pct", 0))

    if etype == "string_present":
        if actual is None or str(actual).strip() == "":
            return False, "expected non-empty string"
        return True, f"got {actual!r}"

    if etype == "numeric_present":
        if actual is None:
            return False, "expected numeric value"
        return True, f"got {actual}"

    if etype == "string":
        expected = str(expect.get("value", ""))
        actual_s = str(actual).strip() if actual is not None else ""
        if actual_s != expected:
            return False, f"expected {expected!r}, got {actual_s!r}"
        return True, f"matched {expected!r}"

    if etype in ("exact", "numeric"):
        if actual is None:
            return False, "query returned NULL"
        try:
            actual_n = float(actual)
            expected_n = float(expect["value"])
        except (TypeError, ValueError, KeyError) as e:
            return False, f"invalid numeric compare: {e}"
        if within_tolerance(actual_n, expected_n, tolerance):
            return True, f"got {actual_n} (baseline {expected_n}, tol {tolerance}%)"
        return False, f"drift: got {actual_n}, baseline {expected_n} (tol {tolerance}%)"

    return False, f"unknown expect type: {etype}"


def run_eval(query: dict, conn, dry_run: bool) -> dict:
    qid = query["id"]
    sql = (query.get("sql") or "").strip()
    expect = query.get("expect") or {}
    result = {
        "id": qid,
        "kind": query.get("kind"),
        "question": query.get("question"),
        "status": "skip",
        "message": "",
        "actual": None,
        "baseline": expect.get("value"),
    }

    if not sql:
        result["status"] = "error"
        result["message"] = "missing sql"
        return result

    if dry_run:
        result["status"] = "dry_run"
        result["message"] = sql
        return result

    if conn is None:
        result["status"] = "skip"
        result["message"] = "no Snowflake credentials"
        return result

    try:
        actual = fetch_scalar(conn, sql)
        result["actual"] = actual
        ok, msg = check_expect(actual, expect)
        result["status"] = "pass" if ok else "fail"
        result["message"] = msg
    except Exception as e:
        result["status"] = "error"
        result["message"] = str(e)

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Run EDGAR data drift evals")
    parser.add_argument("--dry-run", action="store_true", help="Print SQL without executing")
    parser.add_argument("--id", action="append", dest="ids", help="Run specific query id(s)")
    parser.add_argument("--json", action="store_true", help="JSON output")
    args = parser.parse_args()

    load_dotenv()
    doc = load_test_queries()
    queries = doc.get("queries") or []
    if args.ids:
        id_set = set(args.ids)
        queries = [q for q in queries if q.get("id") in id_set]
        if not queries:
            print(f"No queries matched ids: {args.ids}", file=sys.stderr)
            return 1

    conn = None if args.dry_run else connect()
    if not args.dry_run and conn is None:
        print("WARN: Snowflake credentials not found — use --dry-run or set evals/.env", file=sys.stderr)

    results = [run_eval(q, conn, args.dry_run) for q in queries]
    if conn:
        conn.close()

    passed = sum(1 for r in results if r["status"] == "pass")
    failed = sum(1 for r in results if r["status"] == "fail")
    errors = sum(1 for r in results if r["status"] == "error")
    skipped = sum(1 for r in results if r["status"] in ("skip", "dry_run"))

    if args.json:
        print(json.dumps({"summary": {"pass": passed, "fail": failed, "error": errors, "skip": skipped}, "results": results}, indent=2, default=str))
    else:
        print(f"Evals: {len(results)} queries — {passed} pass, {failed} fail, {errors} error, {skipped} skip/dry-run\n")
        for r in results:
            icon = {"pass": "✓", "fail": "✗", "error": "!", "skip": "-", "dry_run": "~"}.get(r["status"], "?")
            print(f"  {icon} {r['id']}: {r['message'] or r['status']}")

    return 1 if failed or errors else 0


if __name__ == "__main__":
    sys.exit(main())
