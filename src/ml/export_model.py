import os

import mlflow
from mlflow.tracking import MlflowClient

MODEL_NAME = "crypto_anomaly_detector"
DST = "model_export"

mlflow.set_tracking_uri("sqlite:///mlflow.db")
os.makedirs(DST, exist_ok=True)

version = MlflowClient().get_model_version_by_alias(MODEL_NAME, "production").version
path = mlflow.artifacts.download_artifacts(
    artifact_uri=f"models:/{MODEL_NAME}@production", dst_path=DST
)

print(f"Version exportée : {version}")
print(f"Dossier : {path}\n")
for root, _, files in os.walk(DST):
    for name in files:
        print(os.path.join(root, name))
