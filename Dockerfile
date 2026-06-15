FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY scripts/ ./scripts/
COPY dbt_weather_pipeline/ ./dbt_weather_pipeline/

RUN chmod +x scripts/run_pipeline.sh

ENV GCP_PROJECT_ID=weather-pipeline-499418
ENV BQ_DATASET=weather_pipeline
ENV DBT_PROFILES_DIR=/app/dbt_weather_pipeline

CMD ["./scripts/run_pipeline.sh"]
