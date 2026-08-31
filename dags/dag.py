
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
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
    dag_id="weather_elt_pipeline",
    default_args=default_args,
    description="Extract weather data, load to Postgres, run dbt",
    schedule_interval="@daily",  # runs once a day
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["weather", "elt", "dbt","pipeline"],
)


def run_extraction_and_load():
    """Task 1: Extract from Open-Meteo API and load to raw schema."""
    from extraction_and_load import run_extraction
    run_extraction()


# --- Define tasks ---
extract_load = PythonOperator(
    task_id="extract_and_load",
    python_callable=run_extraction_and_load,
    dag=dag,
)








dbt_staging = BashOperator(
    task_id='dbt_run_staging',
    bash_command='cd /opt/airflow/dbt_project && dbt run --select stg_hourly_weather --profiles-dir .',
    dag=dag,
)
dbt_fact = BashOperator(
    task_id='dbt_run_fact',
    bash_command='cd /opt/airflow/dbt_project && dbt run --select fct_weather_summary --profiles-dir .',
    dag=dag,
)
dbt_test = BashOperator(
    task_id='dbt_test',
    bash_command='cd /opt/airflow/dbt_project && dbt test --profiles-dir .',
    dag=dag,
)








# --- Set dependencies ---
extract_load >> dbt_staging >> dbt_fact >> dbt_test