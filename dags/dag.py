
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

sys.path.insert(0, "/opt/airflow")

default_args = {
    "owner": "masaki",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

dag = DAG(
    dag_id="github_pr_pipeline",
    default_args=default_args,
    description="Extract GitHub PRs, load to Postgres, run dbt",
    schedule_interval="@daily",  # runs once a day
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["github", "pipeline"],
)


def run_extraction_and_load():
    """Task 1: Extract from GitHub API and load to raw schema."""
    from extraction_and_load import (
        extract_pull_requests,
        transform_prs,
        load_to_postgres,
    )

    raw_data = extract_pull_requests()
    cleaned = transform_prs(raw_data)
    load_to_postgres(cleaned)


def run_dbt():
    """Task 2: Run dbt models."""
    import subprocess
    result = subprocess.run(
        ["dbt", "run", "--project-dir", "/opt/airflow/dbt_project"],
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"dbt run failed: {result.stderr}")


def run_dbt_test():
    """Task 3: Run dbt tests."""
    import subprocess
    result = subprocess.run(
        ["dbt", "test", "--project-dir", "/opt/airflow/dbt_project"],
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.returncode != 0:
        raise Exception(f"dbt test failed: {result.stderr}")


# --- Define tasks ---
extract_load = PythonOperator(
    task_id="extract_and_load",
    python_callable=run_extraction_and_load,
    dag=dag,
)

dbt_run = PythonOperator(
    task_id="dbt_run",
    python_callable=run_dbt,
    dag=dag,
)

dbt_test = PythonOperator(
    task_id="dbt_test",
    python_callable=run_dbt_test,
    dag=dag,
)

# --- Set dependencies (this is what interviewers want to see) ---
extract_load >> dbt_run >> dbt_test