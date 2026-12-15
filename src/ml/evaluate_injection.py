import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from src.ingestion.consumer.database import get_connection
from src.ml.features import FEATURES, compute_features

# --- Réglages de l'expérience ---
SHOCKS = [0.05, 0.10, 0.15, 0.20, 0.30]   # tailles de chocs (en valeur absolue)
N_TRIALS = 10                             # répétitions par taille et par sens
VOLUME_FACTOR = 3                         # le volume triple le jour du choc
VOL_EXCLUDES_TODAY = True                # False = définition de M2 ; True = volatilité des 7 jours AVANT

rng = np.random.default_rng(42)

# 1. Données brutes journalières
with get_connection() as conn:
    raw = pd.read_sql(
        "SELECT coin_id, price_timestamp, price_usd, volume_usd FROM crypto_history", conn
    )
raw = raw[raw["price_timestamp"] % 86400 == 0].copy()
raw["date"] = pd.to_datetime(raw["price_timestamp"], unit="s")
raw = raw.sort_values(["coin_id", "date"]).reset_index(drop=True)

# 2. Modèle entraîné sur les données PROPRES
clean = compute_features(raw, VOL_EXCLUDES_TODAY)
model = IsolationForest(n_estimators=200, contamination=0.01, random_state=42)
model.fit(clean[FEATURES])
clean["is_anomaly"] = model.predict(clean[FEATURES]) == -1
print(f"Référence : {int(clean['is_anomaly'].sum())} anomalies sur {len(clean)} lignes (données d'origine)")

# Anomalies déjà présentes avant toute injection (pour ne pas les compter comme "nouvelles")
base_flags = set(zip(clean.loc[clean["is_anomaly"], "coin_id"], clean.loc[clean["is_anomaly"], "date"]))

# Jours candidats à l'injection : uniquement des jours jugés normaux
normal = clean[~clean["is_anomaly"]]
dates_by_coin = {coin: g["date"].to_numpy() for coin, g in normal.groupby("coin_id")}


def inject(raw, events, shock, direction):
    """Choc de niveau à partir du jour choisi, avec un volume multiplié ce jour-là."""
    df = raw.copy()
    factor = 1 + direction * shock
    for coin_id, day in events.items():
        coin = df["coin_id"] == coin_id
        df.loc[coin & (df["date"] >= day), "price_usd"] *= factor
        df.loc[coin & (df["date"] == day), "volume_usd"] *= VOLUME_FACTOR
    return df


# 3. Expérience
results = []
for shock in SHOCKS:
    for direction in (+1, -1):
        detected = total = extra_alerts = 0
        for _ in range(N_TRIALS):
            # un jour au hasard par monnaie
            events = {coin: pd.Timestamp(rng.choice(dates)) for coin, dates in dates_by_coin.items()}

            feats = compute_features(inject(raw, events, shock, direction), VOL_EXCLUDES_TODAY)
            feats["pred"] = model.predict(feats[FEATURES]) == -1

            keys = list(zip(feats["coin_id"], feats["date"]))
            feats["injected"] = [events.get(c) == d for c, d in keys]
            feats["baseline"] = [(c, d) in base_flags for c, d in keys]

            detected += int((feats["pred"] & feats["injected"]).sum())
            total += int(feats["injected"].sum())
            extra_alerts += int((feats["pred"] & ~feats["injected"] & ~feats["baseline"]).sum())

        results.append({
            "choc": f"{direction * shock:+.0%}",
            "événements": total,
            "détectés": detected,
            "rappel": round(detected / total, 2),
            "alertes supp. / choc": round(extra_alerts / total, 2),
        })

print()
print(pd.DataFrame(results).to_string(index=False))
