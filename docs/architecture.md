# Architecture

## Project Title

Automated Weather Data Pipeline using GCP, Spark, BigQuery, dbt, and Cloud Scheduler

## Main Idea

This project builds an automated data pipeline for weather analysis. It uses one historical data source and one real-time data source. The historical data gives long-term weather patterns, and the real-time API gives current weather conditions.

## Data Sources

The first data source is the Kaggle dataset `Weather in Szeged 2006-2016`. The file name is `weatherHistory.csv`. It is uploaded to Google Cloud Storage.

The second data source is Open-Meteo, a real-time weather API. The Python ETL script calls the API and receives the latest weather data for Szeged.

## Storage Layer

Google Cloud Storage stores the raw CSV file:

```text
gs://weather-pipeline-499418-data/data/weatherHistory.csv
```

This keeps the original historical file separate from the cleaned warehouse tables.

## Spark Processing

Dataproc Serverless runs the Spark script `spark_weather_analysis.py`.

Spark reads the CSV from Cloud Storage, renames the original Kaggle columns, converts data types, removes invalid rows, and adds fixed fields:

- `city = "Szeged"`
- `source_type = "historical_csv"`

Spark writes the clean historical data to:

```text
weather-pipeline-499418.weather_pipeline.weather_history_clean
```

Spark also creates an aggregated summary by weather condition:

```text
weather-pipeline-499418.weather_pipeline.weather_spark_summary
```

The summary contains average temperature, average humidity, average wind speed, and record count.

## Real-Time API ETL

The Python script `weather_api_to_bigquery.py` reads these environment variables:

- `GCP_PROJECT_ID`
- `BQ_DATASET`

It calls Open-Meteo using fixed Szeged coordinates, extracts useful fields, sets `source_type = "realtime_api"`, and loads the record into:

```text
weather-pipeline-499418.weather_pipeline.weather_api_raw
```

## BigQuery Data Warehouse

BigQuery is the central data warehouse.

The project uses these tables:

- `weather_history_clean`
- `weather_api_raw`
- `weather_spark_summary`
- `weather_combined`
- `weather_final`

The clean and raw tables store prepared data. The dbt tables store transformed data for analysis.

## dbt Transformation

dbt runs SQL transformations inside BigQuery.

`weather_combined` combines historical and real-time records using `UNION ALL`. Both sources are shaped into the same column structure.

`weather_final` groups the combined data by date, city, and weather condition. It calculates:

- average temperature
- average humidity
- average wind speed
- record count

## Automation

Cloud Run Job runs the API ETL script and dbt command inside a Docker container.

Cloud Scheduler triggers the Cloud Run Job automatically, for example once per day. This means the real-time API data and dbt final tables can update without manual work.

## Final Output

The final analytical table is:

```text
weather-pipeline-499418.weather_pipeline.weather_final
```

This table can be used for analysis, dashboards, and final presentation results.
