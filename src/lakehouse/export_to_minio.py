import shutil  # noqa: F401  (non utilisé ici, la suppression se fait via s3fs)

import pandas as pd
import s3fs

from src.config import MINIO_ROOT_PASSWORD, MINIO_ROOT_USER
from src.ingestion.consumer.database import get_connection

ENDPOINT = "http://localhost:9000"

storage_options = {
    "key": MINIO_ROOT_USER,
    "secret": MINIO_ROOT_PASSWORD,
    "client_kwargs": {"endpoint_url": ENDPOINT},
}

fs = s3fs.S3FileSystem(**storage_options)


def export_table(table: str, bucket_path: str, partition_name: str, date_format: str):
    """
    Copie une table PostgreSQL en Parquet partitionné dans MinIO.
    On supprime l'ancien contenu avant d'écrire : pas de doublons dans le lac.
    """
    with get_connection() as conn:
        df = pd.read_sql(f"SELECT * FROM {table}", conn)

    if df.empty:
        print(f"{table} est vide : export ignoré.")
        return

    df[partition_name] = pd.to_datetime(df["price_timestamp"], unit="s").dt.strftime(date_format)

    if fs.exists(bucket_path):
        fs.rm(bucket_path, recursive=True)

    df.to_parquet(
        f"s3://{bucket_path}",
        partition_cols=[partition_name],
        storage_options=storage_options,
        coerce_timestamps="us",
        allow_truncated_timestamps=True,
    )
    print(f"{table} : {len(df)} lignes exportées vers s3://{bucket_path}")


if __name__ == "__main__":
    export_table("crypto_history", "bronze/crypto_history", "month", "%Y-%m")
    export_table("crypto_prices", "bronze/crypto_prices", "date", "%Y-%m-%d")
