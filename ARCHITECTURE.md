# Architecture

## Medallion flow

```mermaid
flowchart TD
    Sources[OLTP PostgreSQL / REST / Kafka / files]
    Sources --> Ingest[Incremental Python ingestion]
    Ingest --> Bronze[Bronze: immutable raw JSONL/Parquet]
    Bronze --> Silver[Silver: typed, deduplicated, standardized]
    Silver --> Quality[Quality gates + quarantine]
    Quality --> dbt[dbt staging/intermediate/marts]
    dbt --> Gold[Gold: dimensions, facts, Customer 360]
    Gold --> Warehouse[PostgreSQL or BigQuery]
    Gold --> Redis[Redis serving cache]
    Gold --> BI[Dashboard / BI exports]
    Airflow[Airflow] --> Ingest
    Airflow --> Silver
    Airflow --> dbt
    Airflow --> Quality
```

## Layer responsibilities

**Source systems** behave as OLTP inputs and contain operational records only. **Bronze** preserves payload, source, ingestion timestamp, schema version, and run identifier. **Silver** enforces contracts, standardizes timestamps and numeric types, deduplicates mutable records, and quarantines invalid rows. **Gold** is modeled at explicit grains and contains reusable dimensions, facts, Customer 360, and analytics marts.

## Local versus cloud mode

| Concern | Local mode | Cloud-style mode |
| --- | --- | --- |
| Object storage | Filesystem adapter under `data/lake` | MinIO or S3 URI |
| Warehouse | SQLite validation warehouse or Compose PostgreSQL | BigQuery adapter configuration |
| Streaming | File fallback or Compose Kafka | Managed Kafka |
| Orchestration | Airflow Compose or direct scripts | Managed Airflow |
| BI | Streamlit local app | Metabase, Looker Studio, or Power BI |

## Recovery design

Watermarks are updated only after a successful write. Bronze partition paths are deterministic and use atomic temporary files. Silver writes are replaceable by partition. Consumers persist offsets when Kafka is enabled; malformed payloads are written to the dead-letter path. Redis is never authoritative. Airflow retries transient tasks and allows date-parameterized backfills.

## Scale path

At 1M events, a single MinIO/PostgreSQL/Kafka Compose environment is sufficient for development. At 100M events, use object-store partition pruning, distributed Spark, Kafka partitioning by customer, and incremental dbt models. At 1B+ events, separate ingestion and transformation compute, use managed Kafka and warehouse partition/cluster strategies, enforce schema registry compatibility, and retain only curated serving aggregates in Redis.
