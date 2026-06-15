-- BigQuery setup for:
-- Project: weather-pipeline-499418
-- Dataset: weather_pipeline
-- Location: EU

CREATE SCHEMA IF NOT EXISTS `weather-pipeline-499418.weather_pipeline`
OPTIONS(location = "EU");

CREATE TABLE IF NOT EXISTS `weather-pipeline-499418.weather_pipeline.weather_history_clean` (
  weather_datetime TIMESTAMP,
  city STRING,
  temperature_celsius FLOAT64,
  humidity_percent FLOAT64,
  wind_speed_kmh FLOAT64,
  weather_condition STRING,
  pressure_millibars FLOAT64,
  visibility_km FLOAT64,
  source_type STRING,
  loaded_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS `weather-pipeline-499418.weather_pipeline.weather_api_raw` (
  weather_datetime TIMESTAMP,
  city STRING,
  temperature_celsius FLOAT64,
  humidity_percent FLOAT64,
  wind_speed_kmh FLOAT64,
  weather_condition STRING,
  pressure_millibars FLOAT64,
  source_type STRING,
  loaded_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS `weather-pipeline-499418.weather_pipeline.weather_spark_summary` (
  weather_condition STRING,
  avg_temperature_celsius FLOAT64,
  avg_humidity_percent FLOAT64,
  avg_wind_speed_kmh FLOAT64,
  record_count INT64,
  processed_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS `weather-pipeline-499418.weather_pipeline.weather_combined` (
  weather_datetime TIMESTAMP,
  city STRING,
  temperature_celsius FLOAT64,
  humidity_percent FLOAT64,
  wind_speed_kmh FLOAT64,
  weather_condition STRING,
  pressure_millibars FLOAT64,
  source_type STRING
);

CREATE TABLE IF NOT EXISTS `weather-pipeline-499418.weather_pipeline.weather_final` (
  weather_date DATE,
  city STRING,
  weather_condition STRING,
  avg_temperature_celsius FLOAT64,
  avg_humidity_percent FLOAT64,
  avg_wind_speed_kmh FLOAT64,
  record_count INT64
);
