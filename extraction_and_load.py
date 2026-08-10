import requests
import psycopg2
from psycopg2.extras import Json, execute_values
from dotenv import load_dotenv
import os






def run_extraction():
    ### EXTRACT
    url = 'https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=temperature_2m'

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
    hourly_rows = list(zip(times, temps)) 



    ### LOAD
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS raw.hourly_weather (
        id SERIAL PRIMARY KEY,
        latitude NUMERIC,
        longitude NUMERIC,
        forecast_time TIMESTAMP,
        temperature_c NUMERIC,
        CONSTRAINT hourly_weather_unique_point_time
            UNIQUE (latitude, longitude, forecast_time)
    );
    """

    # Bulk insert using a drop-and-replace strategy (Upsert)
    insert_sql = """
        INSERT INTO raw.hourly_weather (latitude, longitude, forecast_time, temperature_c) 
        VALUES %s
        ON CONFLICT (latitude, longitude, forecast_time) 
        DO UPDATE SET 
            temperature_c = EXCLUDED.temperature_c;
    """

    # Formulate rows for the DB by injecting lat/lon into each element
    db_payload = [(lat, lon, t[0], t[1]) for t in hourly_rows]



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



    cur.execute(create_table_sql)
    execute_values(cur, insert_sql, db_payload)

    conn.commit()
    cur.close()
    conn.close()


        
        




if __name__ == '__main__':
    run_extraction()