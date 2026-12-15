from pathlib import Path

import numpy as np
import pandas as pd

from src.ingestion.consumer.database import get_connection

OUTPUT = Path("data/ml/features_daily.parquet")

with get_connection() as conn:
    df = pd.read_sql(
        "SELECT coin_id, price_timestamp, price_usd, volume_usd FROM crypto_history",
        conn,
    )
print(f"{len(df)} lignes lues depuis crypto_history")

# 1. Écarter la journée incomplète : les points valides sont à minuit UTC pile
df = df[df["price_timestamp"] % 86400 == 0].copy()
print(f"{len(df)} lignes après retrait des points incomplets")

df["date"] = pd.to_datetime(df["price_timestamp"], unit="s")
df = df.sort_values(["coin_id", "date"])

# 2. Variables de variation, calculées monnaie par monnaie
df["return_1d"] = df.groupby("coin_id")["price_usd"].pct_change()
df["volume_change_1d"] = df.groupby("coin_id")["volume_usd"].pct_change()
df["volatility_7d"] = (
    df.groupby("coin_id")["return_1d"]
      .transform(lambda s: s.rolling(7).std())
)

# 3. Nettoyer : valeurs infinies (division par zéro) et lignes incomplètes
df = df.replace([np.inf, -np.inf], np.nan)
df = df.dropna(subset=["return_1d", "volume_change_1d", "volatility_7d"])

# 4. Sauvegarder
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
df.to_parquet(OUTPUT)
print(f"{len(df)} lignes de variables écrites dans {OUTPUT}")

# 5. Contrôles à lire
print("\nLignes par monnaie :")
print(df.groupby("coin_id").size().describe())

print("\nStatistiques des variables :")
print(df[["return_1d", "volume_change_1d", "volatility_7d"]].describe())

print("\n10 plus fortes variations journalières (en valeur absolue) :")
top = df.reindex(df["return_1d"].abs().sort_values(ascending=False).index).head(10)
print(top[["coin_id", "date", "price_usd", "return_1d"]])
