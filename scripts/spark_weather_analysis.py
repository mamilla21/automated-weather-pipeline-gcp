"""
Dataproc Serverless Spark job for the Kaggle Szeged weather dataset.

Input file:
  gs://weather-pipeline-499418-data/data/weatherHistory.csv

Outputs:
  weather-pipeline-499418.weather_pipeline.weather_history_clean
  weather-pipeline-499418.weather_pipeline.weather_spark_summary
"""

from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, col, count, current_timestamp, lit, to_timestamp, trim


PROJECT_ID = "weather-pipeline-499418"
DATASET_ID = "weather_pipeline"
INPUT_PATH = "gs://weather-pipeline-499418-data/data/weatherHistory.csv"
HISTORY_CLEAN_TABLE = f"{PROJECT_ID}:{DATASET_ID}.weather_history_clean"
SPARK_SUMMARY_TABLE = f"{PROJECT_ID}:{DATASET_ID}.weather_spark_summary"
TEMP_GCS_BUCKET = "weather-pipeline-499418-data"


def main() -> None:
    spark = SparkSession.builder.appName("szeged-weather-spark-cleaning").getOrCreate()

    raw_df = (
        spark.read.option("header", "true")
        .option("inferSchema", "true")
        .csv(INPUT_PATH)
    )

    # Rename Kaggle columns to simple warehouse-friendly names.
    cleaned_df = raw_df.select(
        to_timestamp(col("Formatted Date")).alias("weather_datetime"),
        lit("Szeged").alias("city"),
        col("Temperature (C)").cast("double").alias("temperature_celsius"),
        (col("Humidity").cast("double") * 100).alias("humidity_percent"),
        col("Wind Speed (km/h)").cast("double").alias("wind_speed_kmh"),
        trim(col("Summary")).alias("weather_condition"),
        col("Pressure (millibars)").cast("double").alias("pressure_millibars"),
        col("Visibility (km)").cast("double").alias("visibility_km"),
        lit("historical_csv").alias("source_type"),
        current_timestamp().alias("loaded_at"),
    )

    cleaned_df = cleaned_df.where(
        col("temperature_celsius").isNotNull()
        & col("humidity_percent").isNotNull()
        & col("weather_condition").isNotNull()
    )

    (
        cleaned_df.write.format("bigquery")
        .option("table", HISTORY_CLEAN_TABLE)
        .option("temporaryGcsBucket", TEMP_GCS_BUCKET)
        .mode("overwrite")
        .save()
    )

    summary_df = (
        cleaned_df.groupBy("weather_condition")
        .agg(
            avg("temperature_celsius").alias("avg_temperature_celsius"),
            avg("humidity_percent").alias("avg_humidity_percent"),
            avg("wind_speed_kmh").alias("avg_wind_speed_kmh"),
            count("*").alias("record_count"),
        )
        .withColumn("processed_at", current_timestamp())
    )

    (
        summary_df.write.format("bigquery")
        .option("table", SPARK_SUMMARY_TABLE)
        .option("temporaryGcsBucket", TEMP_GCS_BUCKET)
        .mode("overwrite")
        .save()
    )

    spark.stop()


if __name__ == "__main__":
    main()
