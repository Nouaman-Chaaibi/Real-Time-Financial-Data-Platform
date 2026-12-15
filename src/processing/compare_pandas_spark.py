import time

import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

PATH = "data/synthetic_prices"

# ---------- Pandas ----------
t0 = time.perf_counter()
pdf = pd.read_parquet(PATH)
res_pandas = pdf.groupby(["coin_id", "date"], observed=True)["price_usd"].agg(
    ["mean", "max", "min", "count"]
)
t_pandas = time.perf_counter() - t0
print(f"Pandas : {len(pdf):,} lignes lues, {len(res_pandas):,} groupes, {t_pandas:.1f} s")

del pdf   # libère la mémoire avant de lancer Spark

# ---------- Spark ----------
spark = (
    SparkSession.builder
    .appName("compare")
    .master("local[*]")
    .getOrCreate()
)

t0 = time.perf_counter()
sdf = spark.read.parquet(PATH)
res_spark = sdf.groupBy("coin_id", "date").agg(
    F.avg("price_usd").alias("mean"),
    F.max("price_usd").alias("max"),
    F.min("price_usd").alias("min"),
    F.count("*").alias("count"),
)
nb_groupes = res_spark.count()      # ACTION : le calcul s'exécute ici
t_spark = time.perf_counter() - t0
print(f"Spark  : {nb_groupes:,} groupes, {t_spark:.1f} s")

spark.stop()
