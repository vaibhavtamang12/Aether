"""Deterministic, atomic JSONL dataset IO with optional Parquet support."""
from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterable
from pathlib import Path


def write_jsonl(records: Iterable[dict], path: Path) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    fd, temp_name = tempfile.mkstemp(prefix=path.name, dir=path.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, default=str, sort_keys=True) + "\n")
                count += 1
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    return count

def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]

def write_dataset(records: Iterable[dict], path_without_suffix: Path) -> tuple[Path, int]:
    """Write Parquet when an engine exists; otherwise use JSONL without losing data."""
    rows = list(records)
    try:
        import pandas as pd
        frame = pd.DataFrame(rows)
        parquet_path = path_without_suffix.with_suffix(".parquet")
        frame.to_parquet(parquet_path, index=False)
        return parquet_path, len(rows)
    except (ImportError, ValueError, OSError):
        jsonl_path = path_without_suffix.with_suffix(".jsonl")
        return jsonl_path, write_jsonl(rows, jsonl_path)

def read_dataset(path_without_suffix: Path) -> list[dict]:
    parquet_path = path_without_suffix.with_suffix(".parquet")
    if parquet_path.exists():
        import pandas as pd
        return pd.read_parquet(parquet_path).to_dict(orient="records")
    return read_jsonl(path_without_suffix.with_suffix(".jsonl"))
