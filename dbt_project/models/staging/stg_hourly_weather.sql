SELECT
    id,
    latitude,
    longitude,
    forecast_time,
    temperature_c,
    CURRENT_TIMESTAMP AS loaded_at
FROM raw.hourly_weather