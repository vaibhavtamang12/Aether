from __future__ import annotations

from collections import Counter
from datetime import datetime


def funnel_metrics(events: list[dict]) -> dict:
    counts = Counter(event.get("event_type") for event in events)
    users = {event.get("customer_id") for event in events if event.get("customer_id")}
    timestamps = [datetime.fromisoformat(event["event_timestamp"].replace("Z", "+00:00")) for event in events if event.get("event_timestamp")]
    minutes = max(1, int((max(timestamps) - min(timestamps)).total_seconds() / 60) + 1) if timestamps else 1
    return {"events": len(events), "active_users": len(users), "events_per_minute": round(len(events) / minutes, 2), "page_views": counts["page_view"], "product_views": counts["product_view"], "cart_additions": counts["add_to_cart"], "checkouts": counts["checkout"], "purchases": counts["purchase"]}
