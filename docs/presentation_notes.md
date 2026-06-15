# Presentation Notes

## 1. Project Overview

This project is an automated weather data pipeline built with Google Cloud Platform. It uses Spark, BigQuery, dbt, Cloud Run, and Cloud Scheduler. The goal is to process historical and real-time weather data and produce a final analytical table.

## 2. Business Question

The main question is: how can historical weather patterns be combined with real-time weather data to support weather analysis? The final table helps compare and summarize weather by date, city, and condition.

## 3. Data Sources

The first source is the Kaggle dataset `Weather in Szeged 2006-2016`, stored as `weatherHistory.csv`. This is the batch historical source.

The second source is OpenWeather API or a compatible real-time Weather API. This source provides current weather observations.

## 4. GCP Architecture

The CSV file is uploaded to Cloud Storage. Dataproc Serverless Spark reads and processes the CSV. BigQuery stores the cleaned and transformed tables. Cloud Run Job runs the API ETL and dbt. Cloud Scheduler automatically triggers the Cloud Run Job.

## 5. Data Cleaning

The Spark job renames the original Kaggle columns into simpler names. It converts the date field into a timestamp, converts numeric columns, removes rows with missing important values, and adds fixed source fields.

The Python API script extracts the current weather fields and standardizes them into the same structure used by the historical data.

## 6. Spark Processing

Spark creates `weather_history_clean` in BigQuery. It also creates `weather_spark_summary`, which calculates average temperature, average humidity, and average wind speed by weather condition.

## 7. BigQuery Data Warehouse

BigQuery is used as the central warehouse. It stores the cleaned historical data, real-time API data, Spark summary data, combined dbt data, and the final analytical table.

## 8. dbt Transformation

dbt creates `weather_combined` using `UNION ALL` between historical and API data. Then dbt creates `weather_final`, which groups data by weather date, city, and weather condition.

## 9. Automation with Cloud Scheduler

The API ETL and dbt commands are packaged in a Docker container and run as a Cloud Run Job. Cloud Scheduler triggers this job automatically on a schedule, so the pipeline can run without manual commands.

## 10. Results and Conclusion

The final result is the BigQuery table `weather_final`. It contains average temperature, average humidity, average wind speed, and record count. This project demonstrates a complete data engineering pipeline with batch data, real-time data, Spark processing, dbt transformation, and cloud automation.
