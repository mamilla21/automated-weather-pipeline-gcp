{{ config(materialized='table') }}

-- Combine the cleaned historical records and the real-time API records.
-- UNION ALL requires both SELECT statements to return the same columns.

select
    weather_datetime,
    city,
    temperature_celsius,
    humidity_percent,
    wind_speed_kmh,
    weather_condition,
    pressure_millibars,
    source_type
from `weather-pipeline-499418.weather_pipeline.weather_history_clean`

union all

select
    weather_datetime,
    city,
    temperature_celsius,
    humidity_percent,
    wind_speed_kmh,
    weather_condition,
    pressure_millibars,
    source_type
from `weather-pipeline-499418.weather_pipeline.weather_api_raw`
