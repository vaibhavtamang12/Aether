SHELL := /bin/bash
PYTHON ?= python3

.PHONY: install generate seed pipeline ingest silver spark warehouse quality test lint up down logs dbt airflow
install:
	$(PYTHON) -m pip install -r requirements/dev.txt

generate:
	$(PYTHON) -m scripts.generate_data --customers 250 --products 40 --orders 600 --events 1200 --output data/seed

seed: generate

ingest:
	$(PYTHON) -m ingestion.run_batch --input data/seed --output data/lake/bronze

silver:
	$(PYTHON) -m spark.jobs.silver_job --bronze data/lake/bronze --silver data/lake/silver --quarantine data/lake/quarantine

spark: silver

warehouse:
	$(PYTHON) -m warehouse.local_warehouse --silver data/lake/silver --database data/warehouse/customer360.db

quality:
	$(PYTHON) -m quality.validate --silver data/lake/silver --database data/warehouse/customer360.db

pipeline: generate ingest silver warehouse quality

test:
	$(PYTHON) -m pytest -q

lint:
	$(PYTHON) -m ruff check .

up:
	docker compose up -d

down:
	docker compose down -v

logs:
	docker compose logs -f --tail=100

dbt:
	docker compose run --rm dbt run --profiles-dir /root/.dbt

airflow:
	@echo 'DAGs: airflow/dags/daily_batch_pipeline.py airflow/dags/customer_360_pipeline.py airflow/dags/streaming_health_pipeline.py'
