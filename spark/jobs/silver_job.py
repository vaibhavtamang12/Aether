from __future__ import annotations

import argparse
import json
from pathlib import Path

from platform_core.io import read_jsonl, write_jsonl
from spark.transformations.cleaning import (
    deduplicate,
    standardize,
    validate_and_quarantine,
)

CONTRACTS = json.loads(Path("data/schemas/contracts.json").read_text())

def run(bronze: Path, silver: Path, quarantine: Path) -> dict[str, int]:
    counts = {}
    silver.mkdir(parents=True, exist_ok=True); quarantine.mkdir(parents=True, exist_ok=True)
    for table, contract in CONTRACTS.items():
        rows = []
        for path in sorted(bronze.glob(f"source=*/table={table}/**/records.jsonl")):
            rows.extend(item["_raw"] for item in read_jsonl(path))
        good, bad = validate_and_quarantine(rows, contract["required"], table)
        good = standardize(deduplicate(good, contract["key"]), table)
        write_jsonl(good, silver / f"{table}.jsonl")
        if bad: write_jsonl(bad, quarantine / f"{table}.jsonl")
        counts[table] = len(good)
    return counts

def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--bronze", type=Path, default=Path("data/lake/bronze")); parser.add_argument("--silver", type=Path, default=Path("data/lake/silver")); parser.add_argument("--quarantine", type=Path, default=Path("data/lake/quarantine")); args = parser.parse_args(); print(json.dumps(run(args.bronze, args.silver, args.quarantine), indent=2))
if __name__ == "__main__": main()
