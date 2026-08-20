"""Daily orchestration graph; imports safely outside an Airflow runtime."""
try:
    from datetime import datetime, timedelta, timezone

    from airflow import DAG
    from airflow.operators.bash import BashOperator
    with DAG("daily_batch_pipeline", start_date=datetime(2026, 1, 1, tzinfo=timezone.utc), schedule="0 4 * * *", catchup=False, default_args={"retries": 2, "retry_delay": timedelta(minutes=5), "owner": "data-platform"}) as dag:
        extract = BashOperator(task_id="extract_to_bronze", bash_command="python -m ingestion.run_batch --input data/seed --output data/lake/bronze")
        silver = BashOperator(task_id="build_silver", bash_command="python -m spark.jobs.silver_job")
        warehouse = BashOperator(task_id="build_customer_360", bash_command="python -m warehouse.local_warehouse")
        quality = BashOperator(task_id="quality_gate", bash_command="python -m quality.validate --database data/warehouse/customer360.db")
        extract >> silver >> warehouse >> quality
except ImportError:
    dag = None
