"""Low-latency Customer 360 serving adapter with TTL and graceful degradation."""
from __future__ import annotations

import json
from typing import Any


class CustomerCache:
    """Redis-backed cache; unavailable Redis never blocks the source of truth."""

    def __init__(self, url: str = "redis://localhost:6379/0", ttl_seconds: int = 900) -> None:
        self.ttl_seconds = ttl_seconds
        self.client = None
        try:
            import redis

            self.client = redis.Redis.from_url(url, decode_responses=True, socket_connect_timeout=1)
            self.client.ping()
        except (ImportError, OSError, ConnectionError):
            self.client = None

    def get(self, customer_id: str) -> dict[str, Any] | None:
        if self.client is None:
            return None
        value = self.client.get(f"customer:{customer_id}")
        return json.loads(value) if value else None

    def put(self, customer_id: str, payload: dict[str, Any]) -> bool:
        if self.client is None:
            return False
        self.client.setex(f"customer:{customer_id}", self.ttl_seconds, json.dumps(payload, default=str))
        return True

    def invalidate(self, customer_id: str) -> bool:
        if self.client is None:
            return False
        return bool(self.client.delete(f"customer:{customer_id}"))
