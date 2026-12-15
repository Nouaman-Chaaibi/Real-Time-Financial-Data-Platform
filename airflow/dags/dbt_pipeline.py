from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow/dbt/financial_platform"
PROFILES_DIR = "/opt/airflow/dbt-profiles"

with DAG(
    dag_id="dbt_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="@hourly",
    catchup=False,
    tags=["dbt"],
) as dag:
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=(
            f"dbt run --project-dir {PROJECT_DIR} "
            f"--profiles-dir {PROFILES_DIR}"
        ),
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=(
            f"dbt test --project-dir {PROJECT_DIR} "
            f"--profiles-dir {PROFILES_DIR}"
        ),
    )

    dbt_run >> dbt_test
