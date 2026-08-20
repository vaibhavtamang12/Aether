# E-Commerce Customer 360 Data Platform

A production-style, locally runnable **Customer 360 data platform** for an e-commerce business. The repository demonstrates batch and streaming ingestion, an S3-compatible medallion lake, PySpark-compatible transformations, dimensional modeling with SCD Type 2, dbt models and tests, Airflow orchestration, Redis serving, data quality, observability, CI/CD, and a local analytics dashboard.

> Built as a portfolio-grade data platform: the default development path is deterministic, reproducible, and does not require paid cloud infrastructure.

## Architecture

```mermaid
flowchart LR
    A[PostgreSQL source] --> B[Python incremental extract]
    C[REST API] --> B
    D[Kafka clickstream] --> E[Streaming consumer]
    B --> F[(MinIO Bronze)]
    E --> F
    F --> G[PySpark / pandas-compatible Silver]
    G --> H[dbt staging + marts]
    H --> I[(PostgreSQL warehouse)]
    H --> J[(SQLite local validation warehouse)]
    J --> K[Customer 360 + marts]
    K --> L[(Redis serving cache)]
    K --> M[Streamlit dashboard]
    N[Airflow] --> B
    N --> G
    N --> H
    O[Quality + metrics] --> N
```

## Quick start

The fully local validation flow works without Docker and is the fastest way to inspect the platform:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements/dev.txt
make generate
make pipeline
make test
```

The generated sample uses small defaults for a laptop. Scale it with the same deterministic generator:

```bash
python scripts/generate_data.py --customers 100000 --orders 500000 --events 1000000 --output data/seed/large
```

To start the infrastructure services, copy `.env.example` to `.env` and run:

```bash
make up
make seed
make ingest
make silver
make warehouse
make quality
```

The Compose profile includes PostgreSQL, Kafka, Kafka UI, MinIO, Redis, Airflow, Spark, dbt, Prometheus, Grafana, and a dashboard container. `docker compose up -d` is the supported local infrastructure command; the data pipeline itself can also run in a dependency-light local mode for CI.

## Commands

| Command | Purpose |
| --- | --- |
| `make generate` | Generate deterministic synthetic source data |
| `make pipeline` | Run generator, bronze, silver, local warehouse, and quality checks |
| `make ingest` | Copy source JSONL files into partitioned Bronze storage |
| `make silver` | Standardize and deduplicate Bronze into Silver |
| `make warehouse` | Build a local SQLite warehouse and Customer 360 marts |
| `make quality` | Run completeness, uniqueness, validity, and referential checks |
| `make test` | Run unit and end-to-end tests |
| `make up` / `make down` | Start or stop Docker Compose |
| `make dbt` | Run dbt when the local adapter is installed |
| `make airflow` | Print the Airflow DAG entry points |
| `make lint` | Run Ruff when installed |

## Data flow

The platform preserves source payloads in `data/lake/bronze` using `source/table/year/month/day` partitions. Silver transformations enforce the declared contracts, normalize types, deduplicate mutable records by business key and `updated_at`, and write invalid records to `data/lake/quarantine`. The local warehouse is SQLite for fast reproducible tests; PostgreSQL is the production-like local warehouse exposed by Docker Compose. The dbt project targets PostgreSQL and uses incremental models, snapshots, macros, and tests.

## What is implemented

The repository contains working local implementations for the generator, batch ingestion, Bronze/Silver storage, quality validation, dimensional warehouse build, SCD Type 2 customer history, Customer 360 metrics, RFM segmentation, streaming event processing with a Kafka adapter and file fallback, Redis serving with graceful degradation, Airflow DAG definitions, dbt SQL models, Docker infrastructure, and CI workflows. Optional integrations are isolated behind adapters and do not make the default test path depend on external credentials.

## Testing and evidence

The default test suite validates deterministic generation, idempotent ingestion, deduplication, quarantine behavior, SCD Type 2 history, Customer 360 metrics, and the end-to-end local path. Pipeline runs write structured metrics to `data/metrics/pipeline_metrics.jsonl`; the dashboard reads the local warehouse and provides executive, customer, product, marketing, and real-time sections when Streamlit is installed.

## Limitations and honest operating assumptions

The local validation path uses JSONL when Parquet engines are unavailable, while the production container requirements include PyArrow and Spark for Parquet execution. Exactly-once Kafka processing, cloud BigQuery deployment, and external REST authentication are represented by tested adapter boundaries and configuration, not claimed as active capabilities without those services and credentials. Churn is a transparent rule-based segment (no purchase in 90 days), not a machine-learning prediction.

See [`ARCHITECTURE.md`](ARCHITECTURE.md), [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md), [`IMPLEMENTATION_STATUS.md`](IMPLEMENTATION_STATUS.md), and [`docs/runbooks/`](docs/runbooks/) for operational detail.
