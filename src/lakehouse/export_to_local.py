import shutil
from pathlib import Path

import pandas as pd

from src.ingestion.consumer.database import get_connection


def export_table(table: str, output_dir: Path, partition_name: str, date_format: str):
    """
    Copie une table PostgreSQL en Parquet partitionné.
    On repart d'un dossier propre à chaque exécution (export idempotent).
    """
    with get_connection() as conn:
        df = pd.read_sql(f"SELECT * FROM {table}", conn)

    if df.empty:
        print(f"{table} est vide : export ignoré.")
        return

    df[partition_name] = pd.to_datetime(df["price_timestamp"], unit="s").dt.strftime(date_format)

    if output_dir.exists():
        shutil.rmtree(output_dir)

    df.to_parquet(
        output_dir,
        partition_cols=[partition_name],
        coerce_timestamps="us",
        allow_truncated_timestamps=True,
    )
    print(f"{table} : {len(df)} lignes exportées vers {output_dir}")


if __name__ == "__main__":
    # Historique : 1 point par jour -> partition par MOIS (sinon 365 dossiers de 1 ligne)
    export_table("crypto_history", Path("data/crypto_history"), "month", "%Y-%m")
    # Relevés en direct : environ 5 760 lignes/jour -> partition par JOUR
    export_table("crypto_prices", Path("data/crypto_prices"), "date", "%Y-%m-%d")
