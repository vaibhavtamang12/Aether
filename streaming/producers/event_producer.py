"""Kafka-compatible producer with explicit topic and key contracts."""
from __future__ import annotations

import json
from pathlib import Path

from platform_core.io import read_jsonl


def produce(events_path: Path, topic: str = "customer-events", bootstrap_servers: str = "localhost:9092", fallback: Path = Path("data/stream/customer-events.jsonl")) -> int:
    rows = read_jsonl(events_path)
    try:
        from kafka import KafkaProducer
        producer = KafkaProducer(bootstrap_servers=bootstrap_servers, acks="all", retries=5, compression_type="gzip", value_serializer=lambda value: json.dumps(value).encode())
        for row in rows: producer.send(topic, key=row.get("customer_id", "").encode(), value=row)
        producer.flush(); return len(rows)
    except (ImportError, OSError, ConnectionError):
        fallback.parent.mkdir(parents=True, exist_ok=True)
        with fallback.open("a", encoding="utf-8") as handle:
            for row in rows: handle.write(json.dumps(row) + "\n")
        return len(rows)
