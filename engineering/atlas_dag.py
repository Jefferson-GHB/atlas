"""Optional Airflow 3 DAG: run with an Airflow Linux worker and project mounted at ATLAS_ROOT."""
import os
from datetime import datetime, timezone
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

with DAG(
    dag_id="atlas_analytics_build",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["analytics", "dbt", "duckdb"],
) as dag:
    build = BashOperator(
        task_id="validate_transform_publish_report",
        bash_command='cd "$ATLAS_ROOT" && python engineering/run_pipeline.py',
        env={"ATLAS_ROOT": os.environ.get("ATLAS_ROOT", "/opt/atlas")},
        append_env=True,
        retries=1,
    )
