import numpy as np

import pandas as pd

from src.ml.features import FEATURES, compute_features, log_volume_change

DAY = 86400
START = 19_000 * DAY    # un minuit UTC (le timestamp est un multiple de 86400)


def make_raw(n_days=20):
    """2 monnaies, +1 % de prix par jour, un volume qui varie un peu."""
    rows = []
    for index, coin in enumerate(("aaa", "bbb")):
        for d in range(n_days):
            rows.append({
                "coin_id": coin,
                "price_timestamp": START + d * DAY,
                "price_usd": 100.0 * (index + 1) * (1.01 ** d),
                "volume_usd": 1000.0 + d,
            })
    return pd.DataFrame(rows)


def test_nombre_de_lignes_par_monnaie():
    # On perd 7 jours par monnaie : 1 (pas de veille) + 6 (fenêtre de volatilité sur 7 jours)
    out = compute_features(make_raw(20))
    assert len(out) == 2 * (20 - 7)


def test_variations_calculees_monnaie_par_monnaie():
    out = compute_features(make_raw(20))
    # Prix +1 % par jour => rendement constant. Sans groupby, la 1re ligne de "bbb"
    # serait comparée à la dernière de "aaa" et le compte serait faux.
    assert np.allclose(out["return_1d"], 0.01)
    assert (out["volatility_7d"].abs() < 1e-9).all()


def test_point_incomplet_ecarte():
    raw = make_raw(20)
    extra = {"coin_id": "aaa", "price_timestamp": START + 19 * DAY + 16 * 3600 + 30,
             "price_usd": 150.0, "volume_usd": 1000.0}      # point de 16:30, journée en cours
    raw = pd.concat([raw, pd.DataFrame([extra])], ignore_index=True)
    assert len(compute_features(raw)) == 2 * (20 - 7)


def test_valeurs_infinies_ecartees():
    raw = make_raw(20)
    raw.loc[(raw["coin_id"] == "aaa") & (raw["price_timestamp"] == START + 10 * DAY), "volume_usd"] = 0.0
    out = compute_features(raw)     # le jour suivant, le volume passe de 0 à 1011 : variation infinie
    assert len(out) == 2 * (20 - 7) - 1
    assert np.isfinite(out[FEATURES].to_numpy()).all()


def test_volatilite_des_jours_precedents_retire_un_jour():
    out = compute_features(make_raw(20), vol_excludes_today=True)
    assert len(out) == 2 * (20 - 8)


def test_log_volume_change():
    assert log_volume_change(0.0) == 0.0
    assert np.isclose(log_volume_change(1.0), np.log(2))        # volume doublé
    assert np.isfinite(log_volume_change(-1.0))                  # volume tombé à zéro : pas de -infini
