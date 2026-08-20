"""Dedicated Customer 360 refresh DAG entry point."""
try:
    from datetime import datetime, timezone

    from airflow import DAG
    from airflow.operators.bash import BashOperator
    with DAG("customer_360_pipeline", start_date=datetime(2026, 1, 1, tzinfo=timezone.utc), schedule="0 5 * * *", catchup=False) as dag:
        refresh = BashOperator(task_id="refresh_customer_360", bash_command="python -m warehouse.local_warehouse")
except ImportError:
    dag = None
