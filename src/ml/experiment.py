import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from src.ingestion.consumer.database import get_connection
from src.ml.features import FEATURES, compute_features

SHOCKS = [0.05, 0.10, 0.15, 0.20, 0.30]
VOLUME_FACTOR = 3


def load_raw() -> pd.DataFrame:
    with get_connection() as conn:
        raw = pd.read_sql(
            "SELECT coin_id, price_timestamp, price_usd, volume_usd FROM crypto_history", conn
        )
    raw = raw[raw["price_timestamp"] % 86400 == 0].copy()
    raw["date"] = pd.to_datetime(raw["price_timestamp"], unit="s")
    return raw.sort_values(["coin_id", "date"]).reset_index(drop=True)


def inject(raw, events, shock, direction):
    """Choc de niveau à partir du jour choisi, volume multiplié ce jour-là."""
    df = raw.copy()
    factor = 1 + direction * shock
    for coin_id, day in events.items():
        coin = df["coin_id"] == coin_id
        df.loc[coin & (df["date"] >= day), "price_usd"] *= factor
        df.loc[coin & (df["date"] == day), "volume_usd"] *= VOLUME_FACTOR
    return df


def run_experiment(raw, contamination, vol_excludes_today,
                   n_estimators=200, n_trials=10, seed=42):
    """
    Entraîne un Isolation Forest sur les données propres, puis mesure combien de chocs
    injectés il retrouve. Renvoie (modèle, données propres avec décision, tableau de résultats).
    """
    rng = np.random.default_rng(seed)

    clean = compute_features(raw, vol_excludes_today)
    model = IsolationForest(
        n_estimators=n_estimators, contamination=contamination, random_state=42
    )
    model.fit(clean[FEATURES])
    clean["is_anomaly"] = model.predict(clean[FEATURES]) == -1

    base_flags = set(zip(
        clean.loc[clean["is_anomaly"], "coin_id"],
        clean.loc[clean["is_anomaly"], "date"],
    ))
    normal = clean[~clean["is_anomaly"]]
    dates_by_coin = {coin: g["date"].to_numpy() for coin, g in normal.groupby("coin_id")}

    rows = []
    for shock in SHOCKS:
        for direction in (+1, -1):
            detected = total = extra = 0
            for _ in range(n_trials):
                events = {coin: pd.Timestamp(rng.choice(d)) for coin, d in dates_by_coin.items()}
                feats = compute_features(inject(raw, events, shock, direction), vol_excludes_today)
                feats["pred"] = model.predict(feats[FEATURES]) == -1

                keys = list(zip(feats["coin_id"], feats["date"]))
                feats["injected"] = [events.get(c) == d for c, d in keys]
                feats["baseline"] = [(c, d) in base_flags for c, d in keys]

                detected += int((feats["pred"] & feats["injected"]).sum())
                total += int(feats["injected"].sum())
                extra += int((feats["pred"] & ~feats["injected"] & ~feats["baseline"]).sum())

            rows.append({
                "shock": shock, "direction": direction, "events": total,
                "recall": detected / total, "extra_alerts_per_shock": extra / total,
            })

    return model, clean, pd.DataFrame(rows)
