import mlflow
import mlflow.sklearn

from src.ml.experiment import SHOCKS, load_raw, run_experiment
from src.ml.features import FEATURES

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("crypto_anomaly_detection")

CONFIGS = [
    {"contamination": 0.005, "vol_excludes_today": True},
    {"contamination": 0.01,  "vol_excludes_today": True},
    {"contamination": 0.02,  "vol_excludes_today": True},
    {"contamination": 0.05,  "vol_excludes_today": True},
    {"contamination": 0.01,  "vol_excludes_today": False},   # définition de M2, pour comparaison
]

raw = load_raw()

for cfg in CONFIGS:
    run_name = f"cont={cfg['contamination']}_volavant={cfg['vol_excludes_today']}"
    with mlflow.start_run(run_name=run_name):
        # Paramètres : ce qu'on a réglé
        mlflow.log_params(cfg)
        mlflow.log_param("n_estimators", 200)
        mlflow.log_param("features", ",".join(FEATURES))

        model, clean, results = run_experiment(raw, **cfg)

        # Métriques : ce qu'on a mesuré
        mlflow.log_metric("n_anomalies_clean", int(clean["is_anomaly"].sum()))
        for shock, group in results.groupby("shock"):
            tag = int(round(shock * 100))
            mlflow.log_metric(f"recall_{tag}pct", float(group["recall"].mean()))
            mlflow.log_metric(f"extra_alerts_{tag}pct", float(group["extra_alerts_per_shock"].mean()))

        # Le modèle lui-même
        mlflow.sklearn.log_model(
            model,
            name="model",
            skops_trusted_types=["sklearn.tree._tree.Tree"],
        )

        print(run_name, "-> terminé")