from argparse import Namespace

from ingestion.run_batch import run as ingest
from quality.validate import run as quality
from scripts.generate_data import generate
from spark.jobs.silver_job import run as silver
from warehouse.local_warehouse import run as warehouse


def test_local_end_to_end(tmp_path):
    seed, bronze, silver_root, quarantine, db = [tmp_path / name for name in ("seed", "bronze", "silver", "quarantine", "warehouse.db")]
    generate(Namespace(customers=12, products=6, orders=20, events=40, seed=42, output=str(seed), inject_quality_issues=False))
    assert ingest(seed, bronze) > 0
    counts = silver(bronze, silver_root, quarantine)
    assert counts["customers"] == 12 and counts["orders"] == 20
    warehouse(silver_root, db)
    report = quality(silver_root, db)
    assert all(not failures for failures in report.values())
