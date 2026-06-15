#!/usr/bin/env bash
set -euo pipefail

echo "Running real-time weather API ETL..."
python scripts/weather_api_to_bigquery.py

echo "Running dbt transformations..."
cd dbt_weather_pipeline
dbt run --profiles-dir .

echo "Cloud Run pipeline finished."
