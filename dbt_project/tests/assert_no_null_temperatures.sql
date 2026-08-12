
SELECT * FROM {{ ref('stg_hourly_weather') }}
WHERE temperature_c IS NULL