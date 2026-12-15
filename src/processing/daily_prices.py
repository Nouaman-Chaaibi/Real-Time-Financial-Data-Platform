from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("daily_prices")
    .master("local[*]")
    .getOrCreate()
)

df = spark.read.parquet("data/stock_prices")

result = (
    df.groupBy("symbol", "date")
      .agg(
          F.avg("current_price").alias("avg_price"),
          F.max("current_price").alias("max_price"),
          F.min("current_price").alias("min_price"),
          F.count("*").alias("reading_count"),
      )
      .orderBy("symbol", "date")
)

result.show()
input("Entrée pour quitter")
spark.stop()