SELECT
    DATE(forecast_time)         AS forecast_date,
    latitude,
    longitude,
    ROUND(AVG(temperature_c)::numeric, 2)  AS avg_temp_c,
    ROUND(MAX(temperature_c)::numeric, 2)  AS max_temp_c,
    ROUND(MIN(temperature_c)::numeric, 2)  AS min_temp_c,
    COUNT(*)                    AS hour_count
FROM {{ ref('stg_hourly_weather') }}
GROUP BY 1, 2, 3