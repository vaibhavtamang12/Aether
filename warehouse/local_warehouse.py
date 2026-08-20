"""Build a local analytical warehouse with explicit fact grains and SCD2 customer history."""
from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from platform_core.io import read_jsonl


def run(silver: Path, database: Path) -> Path:
    database.parent.mkdir(parents=True, exist_ok=True); conn = sqlite3.connect(database); cur = conn.cursor()
    cur.executescript("""
    DROP TABLE IF EXISTS dim_customer; DROP TABLE IF EXISTS dim_product; DROP TABLE IF EXISTS fact_orders; DROP TABLE IF EXISTS fact_order_items; DROP TABLE IF EXISTS fact_payments; DROP TABLE IF EXISTS fact_returns; DROP TABLE IF EXISTS fact_customer_events; DROP TABLE IF EXISTS customer_360; DROP TABLE IF EXISTS daily_sales;
    CREATE TABLE dim_customer (customer_sk INTEGER PRIMARY KEY AUTOINCREMENT, customer_id TEXT, first_name TEXT, last_name TEXT, email TEXT, country TEXT, state TEXT, city TEXT, signup_date TEXT, customer_status TEXT, effective_from TEXT, effective_to TEXT, is_current INTEGER);
    CREATE UNIQUE INDEX idx_dim_customer_current ON dim_customer(customer_id, is_current);
    CREATE TABLE dim_product (product_id TEXT PRIMARY KEY, product_name TEXT, category_id TEXT, category_name TEXT, brand TEXT, price REAL, cost REAL, inventory_quantity INTEGER);
    CREATE TABLE fact_orders (order_id TEXT PRIMARY KEY, customer_id TEXT, order_timestamp TEXT, order_status TEXT, total_amount REAL, discount_amount REAL, tax_amount REAL, shipping_amount REAL);
    CREATE TABLE fact_order_items (order_item_id TEXT PRIMARY KEY, order_id TEXT, product_id TEXT, quantity INTEGER, unit_price REAL, discount REAL, line_total REAL);
    CREATE TABLE fact_payments (payment_id TEXT PRIMARY KEY, order_id TEXT, customer_id TEXT, payment_status TEXT, amount REAL, transaction_timestamp TEXT);
    CREATE TABLE fact_returns (return_id TEXT PRIMARY KEY, order_id TEXT, order_item_id TEXT, customer_id TEXT, product_id TEXT, quantity INTEGER, return_reason TEXT);
    CREATE TABLE fact_customer_events (event_id TEXT PRIMARY KEY, customer_id TEXT, session_id TEXT, event_type TEXT, product_id TEXT, event_timestamp TEXT, device_type TEXT);
    CREATE TABLE customer_360 (customer_id TEXT PRIMARY KEY, first_order_date TEXT, last_order_date TEXT, total_orders INTEGER, total_spend REAL, average_order_value REAL, total_returns INTEGER, return_rate REAL, favorite_category TEXT, favorite_product TEXT, days_since_last_purchase INTEGER, lifetime_value REAL, customer_tenure INTEGER, engagement_score REAL, segment TEXT);
    CREATE TABLE daily_sales (sales_date TEXT PRIMARY KEY, orders INTEGER, revenue REAL, average_order_value REAL);
    """)
    customers = read_jsonl(silver / "customers.jsonl"); products = read_jsonl(silver / "products.jsonl"); orders = read_jsonl(silver / "orders.jsonl"); items = read_jsonl(silver / "order_items.jsonl"); payments = read_jsonl(silver / "payments.jsonl"); returns = read_jsonl(silver / "returns.jsonl"); events = read_jsonl(silver / "customer_events.jsonl")
    for row in products: cur.execute("INSERT OR REPLACE INTO dim_product VALUES (?,?,?,?,?,?,?,?)", (row["product_id"], row["product_name"], row["category_id"], row["category_name"], row["brand"], row["price"], row["cost"], row["inventory_quantity"]))
    for row in customers:
        effective = row.get("updated_at") or row.get("signup_date") or datetime.now(timezone.utc).isoformat()
        cur.execute("UPDATE dim_customer SET effective_to=?, is_current=0 WHERE customer_id=? AND is_current=1 AND (country<>? OR state<>? OR city<>? OR customer_status<>?)", (effective, row["customer_id"], row["country"], row["state"], row["city"], row["customer_status"]))
        if not cur.execute("SELECT 1 FROM dim_customer WHERE customer_id=? AND is_current=1", (row["customer_id"],)).fetchone(): cur.execute("INSERT INTO dim_customer(customer_id,first_name,last_name,email,country,state,city,signup_date,customer_status,effective_from,effective_to,is_current) VALUES (?,?,?,?,?,?,?,?,?,?,?,1)", (row["customer_id"],row["first_name"],row["last_name"],row["email"],row["country"],row["state"],row["city"],row.get("signup_date"),row["customer_status"],effective,None))
    for row in orders: cur.execute("INSERT OR REPLACE INTO fact_orders VALUES (?,?,?,?,?,?,?,?)", (row["order_id"],row["customer_id"],row["order_timestamp"],row["order_status"],row["total_amount"],row["discount_amount"],row["tax_amount"],row["shipping_amount"]))
    for row in items: cur.execute("INSERT OR REPLACE INTO fact_order_items VALUES (?,?,?,?,?,?,?)", tuple(row[field] for field in ("order_item_id","order_id","product_id","quantity","unit_price","discount","line_total")))
    for row in payments: cur.execute("INSERT OR REPLACE INTO fact_payments VALUES (?,?,?,?,?,?)", tuple(row[field] for field in ("payment_id","order_id","customer_id","payment_status","amount","transaction_timestamp")))
    for row in returns: cur.execute("INSERT OR REPLACE INTO fact_returns VALUES (?,?,?,?,?,?,?)", tuple(row[field] for field in ("return_id","order_id","order_item_id","customer_id","product_id","quantity","return_reason")))
    for row in events: cur.execute("INSERT OR REPLACE INTO fact_customer_events VALUES (?,?,?,?,?,?,?)", tuple(row[field] for field in ("event_id","customer_id","session_id","event_type","product_id","event_timestamp","device_type")))
    cur.executescript("""
    INSERT INTO customer_360 SELECT c.customer_id, MIN(o.order_timestamp), MAX(o.order_timestamp), COUNT(DISTINCT o.order_id), COALESCE(SUM(CASE WHEN o.order_status <> 'cancelled' THEN o.total_amount ELSE 0 END),0), COALESCE(AVG(CASE WHEN o.order_status <> 'cancelled' THEN o.total_amount END),0), COALESCE((SELECT SUM(r.quantity) FROM fact_returns r WHERE r.customer_id=c.customer_id),0), CASE WHEN COUNT(DISTINCT o.order_id)=0 THEN 0 ELSE CAST(COALESCE((SELECT SUM(r.quantity) FROM fact_returns r WHERE r.customer_id=c.customer_id),0) AS REAL)/COUNT(DISTINCT o.order_id) END, (SELECT p.category_name FROM fact_order_items oi JOIN dim_product p ON p.product_id=oi.product_id JOIN fact_orders oo ON oo.order_id=oi.order_id WHERE oo.customer_id=c.customer_id GROUP BY p.category_name ORDER BY SUM(oi.quantity) DESC LIMIT 1), (SELECT oi.product_id FROM fact_order_items oi JOIN fact_orders oo ON oo.order_id=oi.order_id WHERE oo.customer_id=c.customer_id GROUP BY oi.product_id ORDER BY SUM(oi.quantity) DESC LIMIT 1), CAST(julianday('now') - julianday(MAX(o.order_timestamp)) AS INTEGER), COALESCE(SUM(CASE WHEN o.order_status <> 'cancelled' THEN o.total_amount ELSE 0 END),0), CAST(julianday('now') - julianday(MIN(c.signup_date, COALESCE(MIN(o.order_timestamp), c.signup_date))) AS INTEGER), MIN(100, COUNT(DISTINCT e.session_id) * 2.0 + SUM(CASE WHEN e.event_type='purchase' THEN 5 ELSE 0 END)), CASE WHEN MAX(o.order_timestamp) IS NULL THEN 'New' WHEN julianday('now') - julianday(MAX(o.order_timestamp)) > 90 THEN 'Lost' WHEN COUNT(DISTINCT o.order_id) >= 5 THEN 'Champions' WHEN COUNT(DISTINCT o.order_id) >= 2 THEN 'Loyal Customers' ELSE 'Potential Loyalists' END FROM dim_customer c LEFT JOIN fact_orders o ON o.customer_id=c.customer_id LEFT JOIN fact_customer_events e ON e.customer_id=c.customer_id WHERE c.is_current=1 GROUP BY c.customer_id;
    INSERT INTO daily_sales SELECT substr(order_timestamp,1,10), COUNT(*), SUM(total_amount), AVG(total_amount) FROM fact_orders WHERE order_status <> 'cancelled' GROUP BY substr(order_timestamp,1,10);
    """)
    conn.commit(); conn.close(); return database

def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--silver", type=Path, default=Path("data/lake/silver")); parser.add_argument("--database", type=Path, default=Path("data/warehouse/customer360.db")); args = parser.parse_args(); print(run(args.silver, args.database))
if __name__ == "__main__": main()
