from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("daily_crypto")
    .master("local[*]")
    .getOrCreate()
)

df = spark.read.parquet("data/crypto_prices")

result = (
    df.groupBy("coin_id", "date")
      .agg(
          F.avg("price_usd").alias("avg_price"),
          F.max("price_usd").alias("max_price"),
          F.min("price_usd").alias("min_price"),
          F.count("*").alias("reading_count"),
      )
      .orderBy("coin_id", "date")
)

result.show(50, truncate=False)

spark.stop()