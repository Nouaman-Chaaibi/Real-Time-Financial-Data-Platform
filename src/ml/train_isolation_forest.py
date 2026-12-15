import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

INPUT = "data/ml/features_daily.parquet"
OUTPUT = "data/ml/anomalies.parquet"

df = pd.read_parquet(INPUT)

# 1. Transformer le volume : le logarithme comprime les valeurs extrêmes
df["log_volume_change"] = np.log1p(df["volume_change_1d"])

FEATURES = ["return_1d", "log_volume_change", "volatility_7d"]
X = df[FEATURES]

# 2. Entraîner le modèle
model = IsolationForest(
    n_estimators=200,       # nombre d'arbres aléatoires
    contamination=0.01,     # part de points qu'on accepte de marquer comme anomalies (1 %)
    random_state=42,        # graine : mêmes résultats à chaque exécution
)
model.fit(X)

# 3. Scores et décisions
df["anomaly_score"] = -model.score_samples(X)     # plus grand = plus anormal
df["is_anomaly"] = model.predict(X) == -1         # -1 signifie anomalie

# 4. Résultats
n_anomalies = int(df["is_anomaly"].sum())
print(f"{n_anomalies} anomalies détectées sur {len(df)} lignes ({n_anomalies / len(df):.2%})")

cols = ["coin_id", "date", "price_usd", "return_1d", "volume_change_1d", "volatility_7d", "anomaly_score"]
print("\n20 plus fortes anomalies :")
print(df.sort_values("anomaly_score", ascending=False).head(20)[cols].to_string(index=False))

print("\nDates qui concentrent le plus d'anomalies :")
by_date = df[df["is_anomaly"]].groupby("date").size().sort_values(ascending=False).head(10)
print(by_date)

print("\nAnomalies par monnaie :")
print(df[df["is_anomaly"]].groupby("coin_id").size().sort_values(ascending=False))

df.to_parquet(OUTPUT)
print(f"\nRésultats écrits dans {OUTPUT}")
