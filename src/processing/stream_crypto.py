import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, LongType

# Topic passé en argument, par défaut le flux en direct
KAFKA_TOPIC = sys.argv[1] if len(sys.argv) > 1 else "crypto_prices"
print(f"Lecture du topic : {KAFKA_TOPIC}")

spark = (
    SparkSession.builder
    .appName("stream_crypto")
    .master("local[*]")
    .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.13:4.2.1")
    .getOrCreate()
)

raw = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", KAFKA_TOPIC)
    .option("startingOffsets", "earliest")
    .load()
)

schema = StructType([
    StructField("coin_id", StringType()),
    StructField("price_usd", DoubleType()),
    StructField("market_cap_usd", DoubleType()),
    StructField("volume_24h_usd", DoubleType()),
    StructField("price_timestamp", LongType()),
])

parsed = (
    raw.select(F.from_json(F.col("value").cast("string"), schema).alias("data"))
       .select("data.*")
       .dropDuplicates(["coin_id", "price_timestamp"])
)

agg = parsed.groupBy("coin_id").agg(
    F.avg("price_usd").alias("avg_price"),
    F.count("*").alias("nb_releves"),
)

query = (
    agg.writeStream
    .format("console")
    .outputMode("update")
    .option("numRows", 30)
    .start()
)

query.awaitTermination()