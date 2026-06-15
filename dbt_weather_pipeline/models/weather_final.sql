{{ config(materialized='table') }}

-- Final analytical table.
-- This table is grouped by date, city, and weather condition.

select
    date(weather_datetime) as weather_date,
    city,
    weather_condition,
    avg(temperature_celsius) as avg_temperature_celsius,
    avg(humidity_percent) as avg_humidity_percent,
    avg(wind_speed_kmh) as avg_wind_speed_kmh,
    count(*) as record_count
from {{ ref('weather_combined') }}
group by
    weather_date,
    city,
    weather_condition
