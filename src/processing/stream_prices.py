from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, LongType

spark = (
    SparkSession.builder
    .appName("stream_prices")
    .master("local[*]")
    .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.13:4.2.1")
    .getOrCreate()
)

raw = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "stock_prices")
    .option("startingOffsets", "earliest")
    .load()
)


schema = StructType([
    StructField("symbol", StringType()),
    StructField("current_price", DoubleType()),
    StructField("open_price", DoubleType()),
    StructField("high_price", DoubleType()),
    StructField("low_price", DoubleType()),
    StructField("previous_close", DoubleType()),
    StructField("change_value", DoubleType()),
    StructField("change_percent", DoubleType()),
    StructField("market_timestamp", LongType()),
])

parsed = (
    raw.select(F.from_json(F.col("value").cast("string"), schema).alias("data"))
       .select("data.*")
)

agg = parsed.groupBy("symbol").agg(
    F.avg("current_price").alias("avg_price"),
    F.count("*").alias("nb_releves"),
)

query = (
    agg.writeStream
    .format("console")
    .outputMode("update")
    .start()
)

query.awaitTermination()