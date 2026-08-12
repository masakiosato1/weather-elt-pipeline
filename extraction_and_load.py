from typing import Any
import requests
import psycopg2
from psycopg2.extras import Json, execute_values
from dotenv import load_dotenv
import os
from datetime import datetime






def run_extraction():
    ### EXTRACT
    url = 'https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=temperature_2m,wind_speed_10m'

    response = requests.get(url)
    if response.status_code == 200:
        weather_data = response.json()
        # print(weather_data)
    else:
        print(f"Error: Status code {response.status_code}")

    # Extract metadata
    lat = weather_data['latitude']
    lon = weather_data['longitude']

    # Extract and zip the hourly lists together
    times = weather_data['hourly']['time']
    temps = weather_data['hourly']['temperature_2m']
    winds = weather_data['hourly']['wind_speed_10m']
    hourly_rows = list(zip(times, temps, winds)) 



    ### LOAD


    
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS raw.hourly_weather (
        id SERIAL PRIMARY KEY,
        latitude NUMERIC,
        longitude NUMERIC,
        forecast_time TIMESTAMP,
        temperature_c NUMERIC,
        wind_speed NUMERIC,
        CONSTRAINT hourly_weather_unique_point_time
            UNIQUE (latitude, longitude, forecast_time)
    );
    """

    # Bulk insert using a drop-and-replace strategy (Upsert)
    insert_sql = """
        INSERT INTO raw.hourly_weather (latitude, longitude, forecast_time, temperature_c, wind_speed) 
        VALUES %s
        ON CONFLICT (latitude, longitude, forecast_time) 
        DO UPDATE SET 
            temperature_c = EXCLUDED.temperature_c;
    """

    # Formulate rows for the DB by injecting lat/lon into each element
    db_payload = [(lat, lon, t[0], t[1], t[2]) for t in hourly_rows]



    load_dotenv()

    DB_CONFIG = {
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
    }


    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    status = 'success'
    try:
        cur.execute(create_table_sql)
        execute_values(cur, insert_sql, db_payload)
    except Exception as e:
        status = e
        print("Error in extraction and load")
        print(f"Error: {e}")
        raise e


    insert_metadata_sql = f"""
        INSERT INTO raw.pipeline_runs (timestamp, row_count, status) 
        VALUES ('{datetime.now()}', {len(db_payload)}, '{status}');
    """


    try:
        cur.execute(insert_metadata_sql)
    except Exception as e:
        print("Error in inserting metadata")
        print(f"Error: {e}")
        raise e



    try:
        conn.commit()        # ← inside the try, after all your work
    except Exception as e:
        conn.rollback()      # ← only runs if something above failed
        print(f"Error: {e}")
    finally:
        cur.close()
        conn.close()
        print("done")
        raise e


if __name__ == '__main__':
    run_extraction()