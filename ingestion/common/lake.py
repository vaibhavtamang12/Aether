from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from platform_core.io import read_jsonl, write_jsonl


def ingest_file(source_path: Path, bronze_root: Path, source: str = "file", run_id: str = "local") -> tuple[Path, int]:
    table = source_path.stem; now = datetime.now(timezone.utc)
    target = bronze_root / f"source={source}" / f"table={table}" / f"year={now.year:04d}" / f"month={now.month:02d}" / f"day={now.day:02d}" / f"run_id={run_id}" / "records.jsonl"
    rows = read_jsonl(source_path)
    wrapped = [{"_raw": row, "_ingested_at": now.isoformat(), "_source": source, "_schema_version": "1.0", "_run_id": run_id} for row in rows]
    write_jsonl(wrapped, target)
    return target, len(rows)

def discover_records(bronze_root: Path, table: str) -> list[dict]:
    records = []
    for path in sorted(bronze_root.glob(f"source=*/table={table}/**/records.jsonl")):
        records.extend(item["_raw"] for item in read_jsonl(path))
    return records
