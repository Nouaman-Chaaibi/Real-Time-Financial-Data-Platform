import mlflow
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from src.ml.experiment import load_raw
from src.ml.features import compute_features

TEST_SHARE = 0.2   # les 20 % de jours les plus récents servent au test

# 1. Variables : on réutilise celles de la détection d'anomalies, et on ajoute des retards
raw = load_raw()
df = compute_features(raw, vol_excludes_today=False)
df = df.sort_values(["coin_id", "date"]).reset_index(drop=True)

by_coin = df.groupby("coin_id")["return_1d"]
for k in (1, 2, 3, 5):
    df[f"ret_lag{k}"] = by_coin.shift(k)        # rendement d'il y a k jours
df["target"] = by_coin.shift(-1)                # rendement DU LENDEMAIN (ce qu'on veut prédire)

FEATURES = ["return_1d", "ret_lag1", "ret_lag2", "ret_lag3", "ret_lag5",
            "volatility_7d", "log_volume_change"]
df = df.dropna(subset=FEATURES + ["target"])

# 2. Découpage temporel, avec un jour d'écart
dates = np.sort(df["date"].unique())
cut = int(len(dates) * (1 - TEST_SHARE))
train = df[df["date"].isin(dates[:cut])]
test = df[df["date"].isin(dates[cut + 1:])]
print(f"Entraînement : {len(train)} lignes, du {dates[0]} au {dates[cut - 1]}")
print(f"Test         : {len(test)} lignes, du {dates[cut + 1]} au {dates[-1]}")

X_train, y_train = train[FEATURES], train["target"]
X_test, y_test = test[FEATURES], test["target"]


def scores(y_true, y_pred):
    return {
        "MAE": mean_absolute_error(y_true, y_pred),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
    }


# 3. Références
naive_pred = np.zeros(len(test))                       # "demain = aujourd'hui" : rendement nul
mean_pred = np.full(len(test), y_train.mean())         # moyenne du passé

# 4. Modèle (profondeur limitée pour éviter la mémorisation)
model = RandomForestRegressor(
    n_estimators=200, max_depth=5, min_samples_leaf=20, random_state=42, n_jobs=-1
)
model.fit(X_train, y_train)
model_pred = model.predict(X_test)

# 5. Résultats
results = {
    "naive (rendement = 0)": scores(y_test, naive_pred),
    "moyenne du passé": scores(y_test, mean_pred),
    "Random Forest": scores(y_test, model_pred),
}
train_mae = mean_absolute_error(y_train, model.predict(X_train))

print("\nErreur sur le test (en points de rendement) :")
for name, s in results.items():
    print(f"  {name:25s} MAE = {s['MAE']:.4f}   RMSE = {s['RMSE']:.4f}")
print(f"\nRandom Forest : MAE entraînement = {train_mae:.4f}  contre test = {results['Random Forest']['MAE']:.4f}")

gain = 1 - results["Random Forest"]["MAE"] / results["naive (rendement = 0)"]["MAE"]
print(f"Gain du modèle sur la référence naïve (MAE) : {gain:+.1%}")

# 6. Sens de la variation
majority_up = (y_train > 0).mean() >= 0.5
dir_model = (np.sign(model_pred) == np.sign(y_test)).mean()
dir_majority = ((y_test > 0) == majority_up).mean()
direction = "hausse" if majority_up else "baisse"
print(
    f"\nSens correct : modèle = {dir_model:.1%} "
    f"contre toujours « {direction} » = {dir_majority:.1%}"
)

# 7. Importance des variables
imp = sorted(zip(FEATURES, model.feature_importances_), key=lambda x: -x[1])
print("\nImportance des variables :")
for name, value in imp:
    print(f"  {name:20s} {value:.3f}")

# 8. Suivi MLflow (on ne sauvegarde pas le modèle : il ne vaut la peine d'être gardé que s'il bat la référence)
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("crypto_forecasting")
with mlflow.start_run(run_name="rf_next_day_return"):
    mlflow.log_params({"model": "RandomForest", "max_depth": 5, "min_samples_leaf": 20,
                       "n_estimators": 200, "features": ",".join(FEATURES)})
    for name, s in results.items():
        key = name.split(" ")[0]
        mlflow.log_metric(f"mae_{key}", s["MAE"])
        mlflow.log_metric(f"rmse_{key}", s["RMSE"])
    mlflow.log_metric("mae_train_rf", train_mae)
    mlflow.log_metric("directional_accuracy", float(dir_model))
    mlflow.log_metric("directional_accuracy_majority", float(dir_majority))

print("MAE naïve sur l'entraînement :", y_train.abs().mean())
