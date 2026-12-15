import numpy as np
import pytest
from fastapi.testclient import TestClient

from src.api import main


class FakeModel:
    """Faux modèle : on teste l'API (validation, format), pas scikit-learn."""

    def predict(self, X):
        big_move = abs(X["return_1d"].iloc[0]) > 0.2
        return np.array([-1 if big_move else 1])

    def score_samples(self, X):
        big_move = abs(X["return_1d"].iloc[0]) > 0.2
        return np.array([-0.8 if big_move else -0.4])


@pytest.fixture
def client():
    main.state["model"] = FakeModel()
    main.state["version"] = "test"
    # Sans "with", le démarrage (lifespan) n'est PAS exécuté : MLflow n'est pas appelé
    yield TestClient(main.app)
    main.state.clear()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is True


def test_jour_normal(client):
    response = client.post("/anomaly", json={
        "return_1d": 0.001, "volume_change_1d": 0.0, "volatility_7d": 0.028})
    body = response.json()
    assert response.status_code == 200
    assert body["is_anomaly"] is False
    assert body["anomaly_score"] == pytest.approx(0.4)
    assert body["model_name"] == "crypto_anomaly_detector"


def test_gros_mouvement(client):
    response = client.post("/anomaly", json={
        "return_1d": 0.33, "volume_change_1d": 4.7, "volatility_7d": 0.13})
    assert response.status_code == 200
    assert response.json()["is_anomaly"] is True
    assert response.json()["anomaly_score"] == pytest.approx(0.8)


def test_rendement_impossible_rejete(client):
    response = client.post("/anomaly", json={
        "return_1d": -2, "volume_change_1d": 0.0, "volatility_7d": 0.03})
    assert response.status_code == 422


def test_champ_manquant_rejete(client):
    response = client.post("/anomaly", json={"return_1d": 0.01})
    assert response.status_code == 422
