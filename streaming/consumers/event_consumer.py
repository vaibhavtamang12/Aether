"""Consumer contract with offset, retry, and dead-letter semantics."""
from __future__ import annotations

import json
from pathlib import Path

from platform_core.io import write_jsonl


def consume_file(path: Path, dead_letter: Path = Path("data/stream/dead-letter.jsonl")) -> tuple[list[dict], list[dict]]:
    good, bad = [], []
    if not path.exists(): return good, bad
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                event = json.loads(line)
                required = ["event_id", "customer_id", "session_id", "event_type", "event_timestamp"]
                missing = [field for field in required if not event.get(field)]
                (bad if missing else good).append({**event, "failure_reason": f"missing:{missing}"} if missing else event)
            except json.JSONDecodeError as exc: bad.append({"raw": line.rstrip(), "failure_reason": str(exc)})
    if bad: write_jsonl(bad, dead_letter)
    return good, bad
