import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

N = int(sys.argv[1]) if len(sys.argv) > 1 else 5_000_000
NB_COINS = 200
OUTPUT_DIR = Path("data/synthetic_prices")

rng = np.random.default_rng(42)       # graine fixe : on obtient toujours les mêmes données
ids = np.arange(N)

df = pd.DataFrame({
    "coin_id": "synthetic_" + pd.Series(ids % NB_COINS).astype(str).str.zfill(3),
    "price_usd": rng.uniform(1, 1000, N).round(2),
    "volume_24h_usd": rng.uniform(0, 1e7, N).round(2),
    # 200 monnaies fictives, un relevé toutes les 5 minutes
    "price_timestamp": 1_700_000_000 + (ids // NB_COINS) * 300,
})
df["date"] = pd.to_datetime(df["price_timestamp"], unit="s").dt.strftime("%Y-%m-%d")

if OUTPUT_DIR.exists():
    shutil.rmtree(OUTPUT_DIR)

df.to_parquet(OUTPUT_DIR, partition_cols=["date"])
print(f"{len(df):,} lignes SYNTHÉTIQUES écrites dans {OUTPUT_DIR}")
