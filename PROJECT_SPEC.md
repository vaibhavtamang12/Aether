# Project Specification

## Business objective

Unify customer, order, product, payment, return, marketing, and clickstream data so analysts can answer Customer 360, sales, product, retention, attribution, and funnel questions from a governed analytical layer.

## Functional requirements

| Capability | Local implementation |
| --- | --- |
| Batch ingestion | Incremental JSONL extraction with watermarks and idempotent partition writes |
| Streaming ingestion | Kafka producer/consumer adapter with local file fallback and dead-letter handling |
| Data lake | Bronze, Silver, and quarantine directories with partitioned metadata |
| Processing | PySpark job entry points with pandas-compatible local implementation |
| Warehouse | PostgreSQL DDL plus SQLite local validation warehouse |
| Modeling | Star schema, SCD Type 2 customer dimension, facts, and marts |
| Quality | Python validation, dbt tests, and Great Expectations checkpoint scaffold |
| Orchestration | Reusable Airflow DAG definitions with retries and task dependencies |
| Serving | Redis cache adapter with TTL and graceful failure |
| Observability | JSON structured logs and pipeline metrics |
| Delivery | Docker Compose, Make targets, GitHub Actions CI/CD |

## Non-functional requirements

The platform is deterministic under a fixed seed, safe to rerun, modular, observable, testable, and explicit about optional cloud dependencies. Credentials are environment-driven and excluded from version control. The repository is designed to scale by moving the local file and SQLite adapters to MinIO/S3, Spark clusters, PostgreSQL/BigQuery, and managed Kafka without changing business contracts.

## SLAs and failure policy

| Signal | Development target | Failure behavior |
| --- | --- | --- |
| Batch freshness | Daily by 06:00 local time | Airflow retry, alert, and preserve the last successful watermark |
| Streaming lag | Monitor continuously | Retry consumer, write malformed events to dead-letter storage |
| Quality | No critical contract failures | Quarantine invalid rows and block Gold publication |
| Customer 360 | Published after facts and dimensions | Idempotent rebuild of affected partitions |

## Security assumptions

Local credentials are development-only and are supplied through `.env`. Production credentials belong in a secret manager or GitHub Secrets. The platform assumes least-privilege service accounts, network isolation for data services, encrypted transport outside local development, and role-based access to customer data.
