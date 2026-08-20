"""Lightweight streaming health check DAG."""
try:
    from datetime import datetime, timezone

    from airflow import DAG
    from airflow.operators.python import PythonOperator
    from streaming.jobs.streaming_analytics import funnel_metrics
    with DAG("streaming_health_pipeline", start_date=datetime(2026, 1, 1, tzinfo=timezone.utc), schedule="*/15 * * * *", catchup=False) as dag:
        check = PythonOperator(task_id="check_streaming_metrics", python_callable=lambda: funnel_metrics([]))
except ImportError:
    dag = None
