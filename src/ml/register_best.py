import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

from src.ml.experiment import load_raw, run_experiment
from src.ml.features import FEATURES

MODEL_NAME = "crypto_anomaly_detector"
CONFIG = {"contamination": 0.01, "vol_excludes_today": False}

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("crypto_anomaly_detection")

raw = load_raw()

with mlflow.start_run(run_name="final_candidate"):
    mlflow.log_params(CONFIG)
    mlflow.log_param("n_estimators", 200)
    mlflow.log_param("features", ",".join(FEATURES))

    model, clean, results = run_experiment(raw, **CONFIG)

    mlflow.log_metric("n_anomalies_clean", int(clean["is_anomaly"].sum()))
    for shock, group in results.groupby("shock"):
        tag = int(round(shock * 100))
        mlflow.log_metric(f"recall_{tag}pct", float(group["recall"].mean()))
        mlflow.log_metric(f"extra_alerts_{tag}pct", float(group["extra_alerts_per_shock"].mean()))

    # registered_model_name : enregistre le modèle dans le Registry (nouvelle version à chaque exécution)
    mlflow.sklearn.log_model(
        model,
        name="model",
        registered_model_name=MODEL_NAME,
        skops_trusted_types=["sklearn.tree._tree.Tree"],
    )
# Donner l'alias "production" à la dernière version
client = MlflowClient()
versions = client.search_model_versions(f"name='{MODEL_NAME}'")
latest = max(int(v.version) for v in versions)
client.set_registered_model_alias(MODEL_NAME, "production", str(latest))
print(f"Modèle {MODEL_NAME} : version {latest} -> alias 'production'")

# Vérification : recharger le modèle depuis le registre, comme le fera FastAPI
loaded = mlflow.sklearn.load_model(f"models:/{MODEL_NAME}@production")
print("Prédictions du modèle rechargé sur 5 lignes :", loaded.predict(clean[FEATURES].head(5)))
