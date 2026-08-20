from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


class WatermarkStore:
    def __init__(self, path: Path = Path("data/metadata/watermarks.json")) -> None:
        self.path = path; self.path.parent.mkdir(parents=True, exist_ok=True)
    def get(self, pipeline_name: str) -> str | None:
        if not self.path.exists(): return None
        return json.loads(self.path.read_text()).get(pipeline_name, {}).get("last_successful_watermark")
    def commit(self, pipeline_name: str, watermark: str, records_processed: int, run_id: str, status: str = "success") -> None:
        data = json.loads(self.path.read_text()) if self.path.exists() else {}
        data[pipeline_name] = {"last_successful_watermark": watermark, "records_processed": records_processed, "run_id": run_id, "completed_at": datetime.now(timezone.utc).isoformat(), "status": status}
        self.path.write_text(json.dumps(data, indent=2) + "\n")
