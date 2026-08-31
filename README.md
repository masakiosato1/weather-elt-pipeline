# 🌤️ Weather ELT Pipeline

An end-to-end **ELT (Extract, Load, Transform)** pipeline that ingests hourly weather forecast data from the [Open-Meteo API](https://open-meteo.com/), loads it into PostgreSQL, and transforms it using **dbt** — all orchestrated by **Apache Airflow** running in Docker.

## Architecture

```
Open-Meteo API ──▶ Python (extract & load) ──▶ PostgreSQL (raw schema)
                                                       │
                                                       ▼
                                              dbt (staging views)
                                                       │
                                                       ▼
                                              dbt (mart tables)
                                                       │
                                                       ▼
                                              dbt tests (data quality)
```

**Orchestration:** Apache Airflow DAG runs the full pipeline daily — extract → stage → transform → test.

## Tech Stack

| Layer           | Tool                          |
|-----------------|-------------------------------|
| Extraction      | Python + `requests`           |
| Load            | `psycopg2` → PostgreSQL       |
| Transformation  | dbt-postgres                  |
| Orchestration   | Apache Airflow 2.7 (Docker)   |
| Database        | PostgreSQL 15                 |
| Containerization| Docker Compose                |

## Project Structure

```
weather-elt-pipeline/
├── dags/
│   └── dag.py                          # Airflow DAG: extract → dbt stage → dbt mart → dbt test
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   │   └── stg_hourly_weather.sql  # Staging view — cleans raw hourly data
│   │   └── marts/
│   │       └── fct_weather_summary.sql # Fact table — daily weather aggregates
│   ├── tests/
│   │   └── assert_no_null_temperatures.sql
│   ├── dbt_project.yml
│   └── profiles.yml
├── extraction_and_load.py              # Python EL script (API → Postgres)
├── docker-compose.yaml                 # Airflow + Postgres containers
├── requirements-airflow.txt
└── .gitignore
```

## Data Model

### Raw Layer (`raw` schema)
- **`hourly_weather`** — Ingested hourly forecast rows (latitude, longitude, forecast_time, temperature_c, wind_speed). Upsert on `(latitude, longitude, forecast_time)`.
- **`pipeline_runs`** — Run metadata (timestamp, row_count, status).

### Staging Layer (`staging` schema)
- **`stg_hourly_weather`** — View that selects from raw with a `loaded_at` audit timestamp.

### Marts Layer (`marts` schema)
- **`fct_weather_summary`** — Daily aggregates per location: avg/min/max temperature, avg/min/max wind speed, observation count.

## Getting Started

### Prerequisites
- Docker & Docker Compose
- A local PostgreSQL instance with a `pipeline_dev` database and a `raw` schema

### Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/masakiosato1/weather-elt-pipeline.git
   cd weather-elt-pipeline
   ```

2. **Create a `.env` file** in the project root:
   ```env
   DB_HOST=host.docker.internal
   DB_PORT=5432
   DB_NAME=pipeline_dev
   DB_USER=<your_pg_user>
   DB_PASSWORD=<your_pg_password>
   ```

3. **Start Airflow**
   ```bash
   docker compose up airflow-init   # one-time: initializes DB & creates admin user
   docker compose up -d             # starts webserver + scheduler
   ```

4. **Access the Airflow UI** at [http://localhost:8080](http://localhost:8080) (admin / admin)

5. **Unpause the DAG** `weather_elt_pipeline` and trigger a run, or wait for the daily schedule.

### Run dbt manually (outside Airflow)
```bash
cd dbt_project
dbt run --profiles-dir .
dbt test --profiles-dir .
```

## Tests

- **dbt singular test:** `assert_no_null_temperatures` — ensures no null temperature values reach the staging layer.

## What I Learned

- Designing an ELT pipeline end-to-end: API extraction → idempotent loading (upsert) → layered dbt transformations
- Orchestrating multi-step workflows with Airflow (PythonOperator + BashOperator dependency chains)
- Dockerizing Airflow with LocalExecutor and connecting containers to a host-local Postgres
- dbt project structure: staging views vs. materialized mart tables, singular tests, `profiles.yml` configuration

## Future Improvements

- [ ] Add `sources.yml` to formalize the raw table as a dbt source with freshness checks
- [ ] Add `schema.yml` with column descriptions and generic tests (`unique`, `not_null`)
- [ ] Parameterize coordinates to support multiple cities
- [ ] Add CI with GitHub Actions to run `dbt build` on push
- [ ] Integrate a BI layer (e.g., Metabase or Streamlit dashboard)
