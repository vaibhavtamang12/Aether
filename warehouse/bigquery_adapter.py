"""Optional BigQuery boundary; local mode remains the default."""
from __future__ import annotations

import os


def configuration() -> dict:
    return {"project": os.getenv("GCP_PROJECT_ID"), "dataset": os.getenv("GCP_DATASET", "customer360"), "location": os.getenv("GCP_LOCATION", "US"), "partition_field": "order_timestamp", "cluster_fields": ["customer_id", "product_id"]}

def merge_sql(target: str, source: str, key: str) -> str:
    return f"MERGE `{target}` T USING `{source}` S ON T.{key}=S.{key} WHEN MATCHED THEN UPDATE SET T.updated_at=S.updated_at WHEN NOT MATCHED THEN INSERT ROW"
