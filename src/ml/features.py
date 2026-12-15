import numpy as np
import pandas as pd


def log_volume_change(volume_change):
    """Transformation du volume, utilisée à l'entraînement ET dans l'API."""
    return np.log1p(np.clip(volume_change, -0.999, None))


FEATURES = ["return_1d", "log_volume_change", "volatility_7d"]


def compute_features(raw: pd.DataFrame, vol_excludes_today: bool = False) -> pd.DataFrame:
    """
    raw : colonnes coin_id, price_timestamp, price_usd, volume_usd (un point par jour).
    vol_excludes_today : si True, la volatilité porte sur les 7 jours AVANT le jour étudié.
    """
    df = raw[raw["price_timestamp"] % 86400 == 0].copy()
    df["date"] = pd.to_datetime(df["price_timestamp"], unit="s")
    df = df.sort_values(["coin_id", "date"]).reset_index(drop=True)

    df["return_1d"] = df.groupby("coin_id")["price_usd"].pct_change()
    df["volume_change_1d"] = df.groupby("coin_id")["volume_usd"].pct_change()

    def volatility(s):
        s = s.shift(1) if vol_excludes_today else s
        return s.rolling(7).std()

    df["volatility_7d"] = df.groupby("coin_id")["return_1d"].transform(volatility)

    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna(subset=["return_1d", "volume_change_1d", "volatility_7d"]).copy()
    df["log_volume_change"] = log_volume_change(df["volume_change_1d"])
    return df
