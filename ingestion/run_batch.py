from __future__ import annotations

import argparse
import uuid
from pathlib import Path

from ingestion.common.lake import ingest_file
from ingestion.common.watermark import WatermarkStore
from platform_core.logging import logger
from platform_core.metrics import record_metric


def run(input_root: Path, output_root: Path) -> int:
    run_id = uuid.uuid4().hex[:12]; total = 0; store = WatermarkStore()
    for source_file in sorted(input_root.glob("*.jsonl")):
        if source_file.name == "generation_manifest.json": continue
        target, count = ingest_file(source_file, output_root, run_id=run_id)
        pipeline = f"batch_{source_file.stem}"; store.commit(pipeline, str(source_file.stat().st_mtime_ns), count, run_id)
        logger.info("ingested %s records=%s target=%s", source_file.stem, count, target); total += count
    record_metric("batch_ingestion", run_id, "success", total, total, 0, 0.0)
    return total

def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--input", type=Path, default=Path("data/seed")); parser.add_argument("--output", type=Path, default=Path("data/lake/bronze")); args = parser.parse_args(); run(args.input, args.output)
if __name__ == "__main__": main()
