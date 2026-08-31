SELECT
    id,
    latitude,
    longitude,
    forecast_time,
    temperature_c,
    wind_speed,
    CURRENT_TIMESTAMP AS loaded_at
FROM {{source('raw', 'hourly_weather')}}