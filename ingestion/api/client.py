"""REST ingestion adapter with bounded retries and raw-response preservation."""
from __future__ import annotations

import time
from pathlib import Path

import requests

from platform_core.io import write_jsonl


def fetch_json(url: str, output: Path, attempts: int = 3, timeout: int = 15) -> int:
    last_error = None
    for attempt in range(attempts):
        try:
            response = requests.get(url, timeout=timeout); response.raise_for_status(); payload = response.json(); rows = payload if isinstance(payload, list) else [payload]; write_jsonl(rows, output); return len(rows)
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < attempts - 1: time.sleep(2 ** attempt)
    raise RuntimeError(f"REST ingestion failed after {attempts} attempts: {last_error}")
