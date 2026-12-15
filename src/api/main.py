import os
from contextlib import asynccontextmanager

import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from mlflow.tracking import MlflowClient
from pydantic import BaseModel, Field

from src.ml.features import FEATURES, log_volume_change

MODEL_NAME = "crypto_anomaly_detector"
MODEL_URI = f"models:/{MODEL_NAME}@production"

state = {}   # on y garde le modèle chargé


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Charge le modèle au démarrage : depuis un dossier exporté si MODEL_PATH existe, sinon depuis le registre."""
    model_path = os.getenv("MODEL_PATH")
    if model_path:
        state["model"] = mlflow.sklearn.load_model(model_path)
        state["version"] = os.getenv("MODEL_VERSION", "unknown")
    else:
        mlflow.set_tracking_uri("sqlite:///mlflow.db")
        state["model"] = mlflow.sklearn.load_model(MODEL_URI)
        state["version"] = MlflowClient().get_model_version_by_alias(MODEL_NAME, "production").version
    yield
    state.clear()


app = FastAPI(title="Crypto anomaly API", lifespan=lifespan)


class AnomalyRequest(BaseModel):
    return_1d: float = Field(..., gt=-1, description="Variation du prix sur 1 jour (0.05 = +5 %)")
    volume_change_1d: float = Field(..., gt=-1, description="Variation du volume sur 1 jour (1.0 = +100 %)")
    volatility_7d: float = Field(..., ge=0, description="Écart-type des rendements sur 7 jours")


class AnomalyResponse(BaseModel):
    is_anomaly: bool
    anomaly_score: float
    model_name: str
    model_version: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": "model" in state,
        "model_version": state.get("version"),
        "version": str(state.get("version"))
    }


@app.post("/anomaly", response_model=AnomalyResponse)
def detect_anomaly(request: AnomalyRequest):
    # Même transformation qu'à l'entraînement, mêmes colonnes dans le même ordre
    row = pd.DataFrame([{
        "return_1d": request.return_1d,
        "log_volume_change": float(log_volume_change(request.volume_change_1d)),
        "volatility_7d": request.volatility_7d,
    }])[FEATURES]

    model = state["model"]
    return AnomalyResponse(
        is_anomaly=bool(model.predict(row)[0] == -1),
        anomaly_score=float(-model.score_samples(row)[0]),
        model_name=MODEL_NAME,
        model_version=str(state["version"]),
    )
