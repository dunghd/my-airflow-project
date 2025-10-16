from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator


default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


def process_data(**context: Any) -> str:
    """Simple Python callable that represents a processing step."""
    # In a real pipeline this would do work (extract/transform/load).
    print("Processing data...")
    return "processed"


with DAG(
    dag_id="simple_pipeline",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    # Airflow 3.x uses `schedule` instead of the removed `schedule_interval` argument
    schedule="@daily",
    catchup=False,
    tags=["example", "training"],
) as dag:
    start = BashOperator(task_id="start", bash_command='echo "Starting pipeline"')

    # `provide_context` was removed in Airflow 3.x; PythonOperator will pass context to a
    # callable that accepts **kwargs.
    process = PythonOperator(task_id="process", python_callable=process_data)

    end = BashOperator(task_id="end", bash_command='echo "Pipeline complete"')

    start >> process >> end
