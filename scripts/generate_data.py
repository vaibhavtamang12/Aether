"""Generate deterministic, intentionally imperfect e-commerce source data."""
from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from platform_core.io import write_jsonl

FIRST = ["Ava", "Liam", "Mia", "Noah", "Emma", "Oliver", "Ivy", "Ethan", "Sophia", "Leo"]
LAST = ["Sharma", "Smith", "Garcia", "Chen", "Brown", "Patel", "Wilson", "Martin", "Khan", "Kim"]
CATEGORIES = [("cat-electronics", "Electronics"), ("cat-home", "Home"), ("cat-sports", "Sports"), ("cat-beauty", "Beauty"), ("cat-books", "Books")]
EVENTS = ["page_view", "product_view", "add_to_cart", "checkout", "purchase"]

def iso(dt: datetime) -> str: return dt.astimezone(timezone.utc).isoformat()

def generate(args: argparse.Namespace) -> None:
    rng = random.Random(args.seed)
    out = Path(args.output); out.mkdir(parents=True, exist_ok=True)
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    customers = []
    for i in range(1, args.customers + 1):
        signup = base + timedelta(days=rng.randint(0, 210))
        customers.append({"customer_id": f"C{i:06d}", "first_name": rng.choice(FIRST), "last_name": rng.choice(LAST), "email": f"customer{i}@example.com", "phone": f"+1-555-{i % 10000:04d}", "date_of_birth": f"{rng.randint(1970, 2002)}-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}", "gender": rng.choice(["F", "M", "U"]), "country": "US", "state": rng.choice(["CA", "NY", "TX", "WA"]), "city": rng.choice(["Austin", "Boston", "Seattle", "San Diego"]), "signup_date": signup.date().isoformat(), "customer_status": rng.choice(["active", "active", "active", "inactive"]), "updated_at": iso(signup + timedelta(days=rng.randint(0, 30)))})
    products = []
    for i in range(1, args.products + 1):
        category_id, category_name = rng.choice(CATEGORIES); price = round(rng.uniform(8, 800), 2)
        products.append({"product_id": f"P{i:05d}", "product_name": f"{category_name} Item {i}", "category_id": category_id, "category_name": category_name, "brand": rng.choice(["Aether", "Northstar", "Pioneer", "Summit"]), "price": price, "cost": round(price * rng.uniform(.35, .75), 2), "inventory_quantity": rng.randint(0, 500), "product_status": "active", "created_at": iso(base + timedelta(days=rng.randint(0, 30))), "updated_at": iso(base + timedelta(days=rng.randint(31, 210)))})
    orders, items, payments, returns = [], [], [], []
    for i in range(1, args.orders + 1):
        customer = rng.choice(customers); dt = base + timedelta(days=rng.randint(0, 210), minutes=rng.randint(0, 1439)); item_count = rng.randint(1, 3); selected = rng.sample(products, min(item_count, len(products))); subtotal = 0
        order_id = f"O{i:07d}"
        for j, product in enumerate(selected, start=1):
            qty = rng.randint(1, 3); discount = round(product["price"] * rng.choice([0, 0, .05, .1]), 2); line_total = round(qty * product["price"] - discount, 2); subtotal += line_total
            item_id = f"OI{i:07d}-{j}"
            items.append({"order_item_id": item_id, "order_id": order_id, "product_id": product["product_id"], "quantity": qty, "unit_price": product["price"], "discount": discount, "line_total": line_total})
            if rng.random() < .06:
                returns.append({"return_id": f"R{i:07d}-{j}", "order_id": order_id, "order_item_id": item_id, "customer_id": customer["customer_id"], "product_id": product["product_id"], "return_reason": rng.choice(["damaged", "wrong_size", "changed_mind"]), "return_status": "approved", "quantity": 1, "return_timestamp": iso(dt + timedelta(days=rng.randint(2, 20)))})
        discount_amount = round(subtotal * rng.choice([0, 0, .05]), 2); tax = round((subtotal - discount_amount) * .08, 2); shipping = round(0 if subtotal > 75 else 7.99, 2); total = round(subtotal - discount_amount + tax + shipping, 2)
        status = rng.choice(["delivered", "delivered", "shipped", "cancelled"])
        orders.append({"order_id": order_id, "customer_id": customer["customer_id"], "order_timestamp": iso(dt), "order_status": status, "payment_status": "paid" if status != "cancelled" else "refunded", "shipping_country": customer["country"], "shipping_state": customer["state"], "shipping_city": customer["city"], "total_amount": total, "discount_amount": discount_amount, "tax_amount": tax, "shipping_amount": shipping, "updated_at": iso(dt + timedelta(hours=rng.randint(1, 48)))})
        payments.append({"payment_id": f"PAY{i:07d}", "order_id": order_id, "customer_id": customer["customer_id"], "payment_method": rng.choice(["card", "wallet", "bank_transfer"]), "payment_status": "captured" if status != "cancelled" else "refunded", "amount": total, "transaction_timestamp": iso(dt + timedelta(minutes=rng.randint(1, 10)))})
    events = []
    for i in range(1, args.events + 1):
        customer = rng.choice(customers); product = rng.choice(products); dt = base + timedelta(days=rng.randint(0, 210), seconds=rng.randint(0, 86399))
        events.append({"event_id": f"E{i:08d}", "customer_id": customer["customer_id"], "session_id": f"S{rng.randint(1, max(1, args.events // 3)):08d}", "event_type": rng.choice(EVENTS), "product_id": product["product_id"], "page_url": f"/products/{product['product_id']}", "event_timestamp": iso(dt), "device_type": rng.choice(["mobile", "desktop", "tablet"]), "browser": rng.choice(["Chrome", "Safari", "Firefox"]), "country": customer["country"]})
    campaigns = [{"campaign_id": f"CMP{i:03d}", "campaign_name": name, "channel": channel, "start_date": "2026-01-01", "end_date": "2026-12-31", "spend": spend} for i, (name, channel, spend) in enumerate([("New Year", "email", 12000), ("Spring Social", "social", 18000), ("Search Always On", "paid_search", 24000), ("Loyalty", "email", 9000)], 1)]
    if args.inject_quality_issues and customers:
        customers.append(dict(customers[0])); customers[-1]["email"] = None
        if orders: orders.append(dict(orders[0]))
        if events: events.append({**events[0], "event_id": "BAD-EVENT", "customer_id": "UNKNOWN"})
    for name, rows in {"customers": customers, "products": products, "orders": orders, "order_items": items, "payments": payments, "returns": returns, "customer_events": events, "campaigns": campaigns}.items():
        write_jsonl(rows, out / f"{name}.jsonl")
    (out / "generation_manifest.json").write_text(json.dumps({"seed": args.seed, "counts": {"customers": len(customers), "products": len(products), "orders": len(orders), "order_items": len(items), "payments": len(payments), "returns": len(returns), "customer_events": len(events), "campaigns": len(campaigns)}}, indent=2) + "\n", encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--customers", type=int, default=250); parser.add_argument("--products", type=int, default=40); parser.add_argument("--orders", type=int, default=600); parser.add_argument("--events", type=int, default=1200); parser.add_argument("--seed", type=int, default=42); parser.add_argument("--output", default="data/seed"); parser.add_argument("--inject-quality-issues", action="store_true")
    generate(parser.parse_args())

if __name__ == "__main__": main()
