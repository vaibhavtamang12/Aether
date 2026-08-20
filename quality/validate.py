from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from platform_core.io import read_jsonl


def validate_dataset(rows: list[dict], table: str, key: str, required: list[str]) -> list[dict]:
    failures = []; seen = set()
    for row in rows:
        if any(row.get(field) in (None, "") for field in required): failures.append({"table": table, "key": row.get(key), "rule": "required"})
        if row.get(key) in seen: failures.append({"table": table, "key": row.get(key), "rule": "unique"})
        seen.add(row.get(key))
        if table in {"orders", "payments"} and float(row.get("total_amount", row.get("amount", 0)) or 0) < 0: failures.append({"table": table, "key": row.get(key), "rule": "non_negative_amount"})
        if table in {"order_items", "returns"} and int(row.get("quantity", 0) or 0) <= 0: failures.append({"table": table, "key": row.get(key), "rule": "positive_quantity"})
    return failures

def run(silver: Path, database: Path | None = None) -> dict:
    contracts = json.loads(Path("data/schemas/contracts.json").read_text()); report = {}
    for table, contract in contracts.items(): report[table] = validate_dataset(read_jsonl(silver / f"{table}.jsonl"), table, contract["key"], contract["required"])
    if database and database.exists():
        conn = sqlite3.connect(database); orphan_orders = conn.execute("SELECT COUNT(*) FROM fact_orders o LEFT JOIN dim_customer c ON o.customer_id=c.customer_id WHERE c.customer_id IS NULL").fetchone()[0]; conn.close(); report["referential_integrity"] = [] if orphan_orders == 0 else [{"rule": "orders_customer_fk", "count": orphan_orders}]
    return report

def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--silver", type=Path, default=Path("data/lake/silver")); parser.add_argument("--database", type=Path); args = parser.parse_args(); report = run(args.silver, args.database); print(json.dumps({"passed": sum(not v for v in report.values()), "failures": report}, indent=2)); raise SystemExit(1 if any(report.values()) else 0)
if __name__ == "__main__": main()
