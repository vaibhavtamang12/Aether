# Local development runbook

Start with `make pipeline && make test`. If the quality gate fails, inspect `data/lake/quarantine` and `data/metrics/pipeline_metrics.jsonl`. For Docker failures, use `docker compose ps`, `docker compose logs <service>`, and verify that `.env` contains only local development values. The local SQLite warehouse is disposable and can be rebuilt with `rm -f data/warehouse/customer360.db && make pipeline`.
