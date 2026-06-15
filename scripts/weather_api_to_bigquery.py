"""
Real-time weather API to BigQuery ETL.

The script calls Open-Meteo current weather API for Szeged, cleans the
response, and loads one current weather record into BigQuery.

Environment variables:
  GCP_PROJECT_ID  Optional. Defaults to weather-pipeline-499418.
  BQ_DATASET      Optional. Defaults to weather_pipeline.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import requests
from google.cloud import bigquery


PROJECT_ID = os.getenv("GCP_PROJECT_ID", "weather-pipeline-499418")
DATASET_ID = os.getenv("BQ_DATASET", "weather_pipeline")
TABLE_ID = "weather_api_raw"
CITY = "Szeged"
LATITUDE = 46.2530
LONGITUDE = 20.1414


def call_open_meteo_api() -> dict[str, Any]:
    """Call Open-Meteo current weather API for Szeged."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,pressure_msl,weather_code",
        "timezone": "Europe/Budapest",
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def weather_code_to_condition(code: int) -> str:
    """Map common Open-Meteo weather codes to readable conditions."""
    if code == 0:
        return "Clear"
    if code in {1, 2, 3}:
        return "Cloudy"
    if code in {45, 48}:
        return "Foggy"
    if code in {51, 53, 55, 61, 63, 65, 80, 81, 82}:
        return "Rain"
    if code in {71, 73, 75, 77, 85, 86}:
        return "Snow"
    if code in {95, 96, 99}:
        return "Thunderstorm"
    return "Unknown"


def clean_open_meteo_response(api_response: dict[str, Any]) -> dict[str, Any]:
    """Clean Open-Meteo current weather response into the BigQuery schema."""
    current = api_response.get("current", {})
    weather_code = int(current.get("weather_code", -1))

    return {
        "weather_datetime": current.get("time", datetime.now(timezone.utc).isoformat()),
        "city": CITY,
        "temperature_celsius": float(current.get("temperature_2m", 0.0)),
        "humidity_percent": float(current.get("relative_humidity_2m", 0.0)),
        "wind_speed_kmh": float(current.get("wind_speed_10m", 0.0)),
        "weather_condition": weather_code_to_condition(weather_code),
        "pressure_millibars": float(current.get("pressure_msl", 0.0)),
        "source_type": "realtime_api",
        "loaded_at": datetime.now(timezone.utc).isoformat(),
    }


def load_to_bigquery(record: dict[str, Any]) -> None:
    """Append the cleaned API record to the BigQuery raw table."""
    client = bigquery.Client(project=PROJECT_ID)
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

    errors = client.insert_rows_json(table_id, [record])
    if errors:
        raise RuntimeError(f"BigQuery insert failed: {errors}")

    print(f"Loaded real-time weather record into {table_id}")


def main() -> None:
    raw_weather = call_open_meteo_api()
    cleaned_weather = clean_open_meteo_response(raw_weather)
    load_to_bigquery(cleaned_weather)


if __name__ == "__main__":
    main()
