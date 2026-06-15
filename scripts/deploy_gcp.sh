#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="weather-pipeline-499418"
REGION="europe-west1"
REPOSITORY="weather-pipeline-repo"
IMAGE="weather-pipeline"
JOB_NAME="weather-api-dbt-job"

gcloud config set project "${PROJECT_ID}"

gcloud services enable \
  bigquery.googleapis.com \
  storage.googleapis.com \
  dataproc.googleapis.com \
  run.googleapis.com \
  cloudscheduler.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com

gcloud artifacts repositories create "${REPOSITORY}" \
  --repository-format=docker \
  --location="${REGION}" \
  --description="Docker images for the weather data pipeline" || true

gcloud builds submit \
  --tag "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${IMAGE}:latest"

gcloud run jobs create "${JOB_NAME}" \
  --image "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${IMAGE}:latest" \
  --region "${REGION}" \
  --set-env-vars "GCP_PROJECT_ID=${PROJECT_ID},BQ_DATASET=weather_pipeline,WEATHER_CITY=Szeged" \
  || gcloud run jobs update "${JOB_NAME}" \
    --image "${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${IMAGE}:latest" \
    --region "${REGION}" \
    --set-env-vars "GCP_PROJECT_ID=${PROJECT_ID},BQ_DATASET=weather_pipeline,WEATHER_CITY=Szeged"

echo "Deployment complete. The real-time API uses Open-Meteo and does not need an API key."
