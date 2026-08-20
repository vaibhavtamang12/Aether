# ADR 0001: local-first adapters

The default path uses filesystem Bronze/Silver and SQLite validation because it is reproducible in CI and does not require paid infrastructure. PostgreSQL, MinIO, Kafka, Redis, Spark, dbt, Airflow, BigQuery, and BI services remain available through explicit adapters and Compose services. This keeps the business logic testable while preserving a credible production migration path.
