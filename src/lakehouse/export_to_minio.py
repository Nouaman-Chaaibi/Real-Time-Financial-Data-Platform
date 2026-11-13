import pandas as pd

from src.config import MINIO_ROOT_PASSWORD, MINIO_ROOT_USER
from src.ingestion.consumer.database import get_connection


storage_options = {
    "key": MINIO_ROOT_USER,
    "secret": MINIO_ROOT_PASSWORD,
    "client_kwargs": {"endpoint_url": "http://localhost:9000"},
}

with get_connection() as conn:
    df = pd.read_sql("SELECT * FROM stock_prices", conn)

if df.empty:
    raise RuntimeError("La table stock_prices ne contient aucune donnée à exporter.")

df["date"] = (
    pd.to_datetime(df["market_timestamp"], unit="s")
    .dt.strftime("%Y-%m-%d")
)

df.to_parquet(
    "s3://bronze/stock_prices",
    partition_cols=["date"],
    storage_options=storage_options,
)

print(f"{len(df)} lignes exportées vers MinIO.")