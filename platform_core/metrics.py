"""Pipeline metrics sink for lightweight observability."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def record_metric(pipeline: str, run_id: str, status: str, records_read: int, records_written: int, records_rejected: int, duration_seconds: float, path: Path = Path("data/metrics/pipeline_metrics.jsonl")) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"pipeline": pipeline, "run_id": run_id, "status": status, "records_read": records_read, "records_written": records_written, "records_rejected": records_rejected, "duration_seconds": round(duration_seconds, 4), "timestamp": datetime.now(timezone.utc).isoformat()}
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")
