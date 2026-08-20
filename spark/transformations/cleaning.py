"""Silver transformations implemented with pandas-compatible operations."""
from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timezone


def deduplicate(rows: Iterable[dict], key: str, updated_field: str = "updated_at") -> list[dict]:
    latest = {}
    for row in rows:
        value = row.get(key)
        if value is None: continue
        if value not in latest or str(row.get(updated_field, "")) >= str(latest[value].get(updated_field, "")): latest[value] = row
    return list(latest.values())

def validate_and_quarantine(rows: Iterable[dict], required: list[str], table: str) -> tuple[list[dict], list[dict]]:
    good, bad = [], []
    for row in rows:
        missing = [field for field in required if row.get(field) in (None, "")]
        if missing: bad.append({"table": table, "record": row, "failure_reason": f"missing_required:{','.join(missing)}", "quarantined_at": datetime.now(timezone.utc).isoformat()})
        else: good.append(row)
    return good, bad

def standardize(rows: Iterable[dict], table: str) -> list[dict]:
    result = []
    for row in rows:
        clean = dict(row)
        for field in ("total_amount", "discount_amount", "tax_amount", "shipping_amount", "amount", "price", "cost", "line_total", "unit_price", "discount", "spend"):
            if field in clean and clean[field] is not None: clean[field] = round(float(clean[field]), 2)
        for field in ("quantity", "inventory_quantity"):
            if field in clean and clean[field] is not None: clean[field] = int(clean[field])
        result.append(clean)
    return result
