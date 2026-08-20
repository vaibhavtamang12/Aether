"""Environment-driven settings with no committed credentials."""
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_root: Path = Path(os.getenv("DATA_ROOT", "data"))
    bronze_root: Path = Path(os.getenv("BRONZE_ROOT", "data/lake/bronze"))
    silver_root: Path = Path(os.getenv("SILVER_ROOT", "data/lake/silver"))
    quarantine_root: Path = Path(os.getenv("QUARANTINE_ROOT", "data/lake/quarantine"))
    warehouse_path: Path = Path(os.getenv("WAREHOUSE_PATH", "data/warehouse/customer360.db"))
    kafka_bootstrap_servers: str = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    minio_endpoint: str = os.getenv("MINIO_ENDPOINT", "http://localhost:9000")

    def ensure_directories(self) -> None:
        for path in (self.data_root, self.bronze_root, self.silver_root, self.quarantine_root, self.warehouse_path.parent):
            path.mkdir(parents=True, exist_ok=True)

settings = Settings()
