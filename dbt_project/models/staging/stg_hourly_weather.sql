SELECT
    id,
    latitude,
    longitude,
    forecast_time,
    temperature_c,
    wind_speed,
    CURRENT_TIMESTAMP AS loaded_at
FROM raw.hourly_weather