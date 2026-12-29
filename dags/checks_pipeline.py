from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

DAY = "{{ macros.ds_add(ds, -1) }}"  # чеки за вчера
PROJECT = "/opt/airflow/project"

with DAG(
    dag_id="checks_pipeline",
    schedule="0 2 * * *",  # каждый день в 02:00 UTC = 07:00 по Ташкенту
    start_date=datetime(2026, 12, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=1)},
) as dag:
    generate = BashOperator(
        task_id="generate",
        bash_command="python scripts/generate_checks.py " + DAY,
        cwd=PROJECT,
    )

    upload_s3 = BashOperator(
        task_id="upload_s3",
        bash_command="python scripts/upload_s3.py data/checks_" + DAY + ".csv",
        cwd=PROJECT,
    )

    load_raw = BashOperator(
        task_id="load_raw",
        bash_command="python scripts/load_raw.py " + DAY,
        cwd=PROJECT,
    )

    clean = BashOperator(
        task_id="clean",
        bash_command="python scripts/run_sql.py sql/clean/01_checks.sql " + DAY,
        cwd=PROJECT,
    )

    mart = BashOperator(
        task_id="mart",
        bash_command="python scripts/run_sql.py sql/mart/01_sales_daily.sql " + DAY,
        cwd=PROJECT,
    )

    load_ch = BashOperator(
        task_id="load_ch",
        bash_command="python scripts/load_ch.py " + DAY,
        cwd=PROJECT,
    )

    check = BashOperator(
        task_id="check",
        bash_command="python scripts/check_day.py " + DAY,
        cwd=PROJECT,
        retries=0,
    )

    generate >> upload_s3 >> load_raw >> clean >> [mart, load_ch] >> check