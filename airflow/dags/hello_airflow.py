from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator


def hello():
    print("Hello Financial Data Platform!")
    print("Mon premier DAG fonctionne.")


with DAG(
    dag_id="hello_financial_platform",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    tags=["learning"],
) as dag:

    hello_task = PythonOperator(
        task_id="say_hello",
        python_callable=hello,
    )
