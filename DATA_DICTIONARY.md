# Data Dictionary

## Source and core entities

| Entity | Grain | Key fields | Important attributes |
| --- | --- | --- | --- |
| customers | One row per customer version in source | `customer_id` | identity, geography, status, `updated_at` |
| products | One row per product version | `product_id` | category, brand, price, cost, inventory, status |
| orders | One row per order | `order_id` | customer, order time, status, payment status, totals |
| order_items | One row per order line | `order_item_id` | order, product, quantity, prices, line total |
| payments | One row per payment transaction | `payment_id` | order, method, status, amount, transaction time |
| returns | One row per return line | `return_id` | order item, product, reason, quantity, status |
| customer_events | One row per clickstream event | `event_id` | session, event type, product, event time, device |
| campaigns | One row per campaign | `campaign_id` | channel, dates, spend |

## Gold model grains

| Table | Grain | Measures |
| --- | --- | --- |
| `dim_customer` | One row per customer history version | SCD dates, current flag |
| `dim_product` | One row per product | price, cost, inventory |
| `dim_date` | One row per calendar date | year, month, week, quarter |
| `fact_orders` | One row per order | gross, discount, tax, shipping, net |
| `fact_order_items` | One row per order item | quantity, revenue, discount |
| `fact_payments` | One row per payment | amount |
| `fact_returns` | One row per return line | quantity |
| `fact_customer_events` | One row per event | event counts |
| `customer_360` | One row per current customer | spend, orders, CLV, RFM, engagement |

## Contract conventions

Identifiers are non-empty strings. ISO-8601 timestamps are normalized to UTC. Money is represented as decimal-compatible numeric values. Quantities are positive integers. Invalid records retain the original payload and a failure reason under quarantine.
