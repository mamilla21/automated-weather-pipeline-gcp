# Automated Weather Data Pipeline using GCP, Spark, BigQuery, dbt, and Cloud Scheduler

## 1. Project Overview

This is a beginner-friendly university data engineering project built on Google Cloud Platform.

The project combines two weather data sources:

1. Historical weather data from Kaggle: `Weather in Szeged 2006-2016`
2. Real-time weather data from Open-Meteo API

The pipeline loads, cleans, processes, and transforms weather data using:

- Google Cloud Storage
- Dataproc Serverless Spark
- BigQuery
- dbt
- Cloud Run Jobs
- Cloud Scheduler

Final BigQuery dataset:

```text
weather-pipeline-499418.weather_pipeline
```

## 2. Architecture

The pipeline works like this:

1. Upload `weatherHistory.csv` to Google Cloud Storage.
2. Dataproc Serverless Spark reads the CSV from Cloud Storage.
3. Spark cleans the Kaggle columns and writes `weather_history_clean`.
4. Spark creates `weather_spark_summary` with averages by weather condition.
5. A Python script calls a real-time Weather API.
6. Python cleans the API response and writes `weather_api_raw`.
7. dbt combines historical and real-time data into `weather_combined`.
8. dbt creates the analytical final table `weather_final`.
9. Cloud Run Job runs the Python API ETL and dbt.
10. Cloud Scheduler triggers the Cloud Run Job automatically.

## 3. GCP Services Used

- Cloud Storage: stores the Kaggle CSV file.
- Dataproc Serverless: runs the Spark job.
- BigQuery: stores clean, summary, combined, and final tables.
- dbt: performs SQL transformations in BigQuery.
- Cloud Run Jobs: runs the Python API ETL and dbt in a container.
- Cloud Scheduler: automatically starts the Cloud Run Job.
- Artifact Registry: stores the Docker image.
- Cloud Build: builds the Docker image.

## 4. Setup Commands

Open Windows PowerShell in this folder:

```powershell
cd C:\Users\aakas\automated_weather_pipeline_gcp
```

Login to Google Cloud:

```powershell
gcloud auth login
gcloud auth application-default login
gcloud config set project weather-pipeline-499418
```

Enable required APIs:

```powershell
gcloud services enable bigquery.googleapis.com storage.googleapis.com dataproc.googleapis.com run.googleapis.com cloudscheduler.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com
```

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

## 5. How to Create BigQuery Dataset and Tables

The SQL file creates the dataset and required tables in EU location.

Run this command from PowerShell:

```powershell
Get-Content -Raw scripts/create_bigquery_tables.sql | bq query --use_legacy_sql=false --location=EU
```

Tables created:

- `weather_history_clean`
- `weather_api_raw`
- `weather_spark_summary`
- `weather_combined`
- `weather_final`

## 6. How to Upload CSV to Cloud Storage

Download the Kaggle file:

```text
weatherHistory.csv
```

Create the bucket:

```powershell
gsutil mb -l EU gs://weather-pipeline-499418-data
```

Upload the CSV:

```powershell
gsutil cp weatherHistory.csv gs://weather-pipeline-499418-data/data/weatherHistory.csv
```

The Spark script expects this exact path:

```text
gs://weather-pipeline-499418-data/data/weatherHistory.csv
```

Upload the Spark script to Cloud Storage. This avoids Windows path issues when submitting Dataproc Serverless jobs:

```powershell
gsutil cp scripts\spark_weather_analysis.py gs://weather-pipeline-499418-data/jobs/spark_weather_analysis.py
```

## 7. How to Run Spark Using Dataproc Serverless

Run the Spark job:

```powershell
$BATCH_ID="weather-szeged-spark-$(Get-Date -Format yyyyMMddHHmmss)"
gcloud dataproc batches submit pyspark gs://weather-pipeline-499418-data/jobs/spark_weather_analysis.py --region=europe-west1 --batch=$BATCH_ID
```

Spark writes:

- `weather_history_clean`
- `weather_spark_summary`

## 8. How to Run the Real-Time API ETL

Set environment variables in PowerShell. Open-Meteo does not require an API key.

```powershell
$env:WEATHER_CITY="Szeged"
$env:GCP_PROJECT_ID="weather-pipeline-499418"
$env:BQ_DATASET="weather_pipeline"
```

Run the script:

```powershell
python scripts/weather_api_to_bigquery.py
```

This writes one real-time row to:

```text
weather-pipeline-499418.weather_pipeline.weather_api_raw
```

## 9. How to Run dbt

Go into the dbt folder:

```powershell
cd dbt_weather_pipeline
```

Test the dbt connection:

```powershell
dbt debug --profiles-dir .
```

Run dbt:

```powershell
dbt run --profiles-dir .
```

dbt creates:

- `weather_combined`
- `weather_final`

Return to the main folder:

```powershell
cd ..
```

## 10. How to Deploy Cloud Run Job

Create Artifact Registry:

```powershell
gcloud artifacts repositories create weather-pipeline-repo --repository-format=docker --location=europe-west1 --description="Docker images for weather pipeline"
```

Build and push the Docker image:

```powershell
gcloud builds submit --tag europe-west1-docker.pkg.dev/weather-pipeline-499418/weather-pipeline-repo/weather-pipeline:latest
```

Create the Cloud Run Job:

```powershell
gcloud run jobs create weather-api-dbt-job --image europe-west1-docker.pkg.dev/weather-pipeline-499418/weather-pipeline-repo/weather-pipeline:latest --region europe-west1 --set-env-vars GCP_PROJECT_ID=weather-pipeline-499418,BQ_DATASET=weather_pipeline,WEATHER_CITY=Szeged
```

Run the job manually:

```powershell
gcloud run jobs execute weather-api-dbt-job --region europe-west1
```

The file `scripts/deploy_gcp.sh` contains the same deployment flow for Bash environments.

## 11. How Cloud Scheduler Automates the Pipeline

Cloud Scheduler sends an authenticated request to Cloud Run Job.

Example daily schedule at 6:00 AM:

```powershell
gcloud scheduler jobs create http weather-pipeline-daily --location=europe-west1 --schedule="0 6 * * *" --uri="https://europe-west1-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/weather-pipeline-499418/jobs/weather-api-dbt-job:run" --http-method=POST --oauth-service-account-email=PROJECT_NUMBER-compute@developer.gserviceaccount.com
```

The verified Cloud Run Jobs v2 URI is:

```powershell
gcloud scheduler jobs create http weather-pipeline-daily --location=europe-west1 --schedule="0 6 * * *" --time-zone="Europe/Berlin" --uri="https://run.googleapis.com/v2/projects/weather-pipeline-499418/locations/europe-west1/jobs/weather-api-dbt-job:run" --http-method=POST --oauth-service-account-email=weather-scheduler-sa@weather-pipeline-499418.iam.gserviceaccount.com
```

Replace `PROJECT_NUMBER-compute@developer.gserviceaccount.com` with a service account that has permission to run the Cloud Run Job.

## 12. Final Project Status

This project is ready as a complete university data engineering project scaffold.

Included:

- Spark cleaning and aggregation for Kaggle Szeged weather data
- Real-time Open-Meteo API ingestion
- BigQuery table creation SQL
- dbt transformations
- Dockerfile for Cloud Run Job
- Cloud Scheduler explanation
- Architecture documentation
- Presentation speaking notes

The final result table is:

```text
weather-pipeline-499418.weather_pipeline.weather_final
```
