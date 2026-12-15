import pytest

from src.ingestion.producer import coingecko_client


class FakeResponse:
    """Fausse réponse HTTP : aucun appel réseau, aucun crédit consommé."""

    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


def test_un_seul_appel_pour_toutes_les_monnaies(monkeypatch):
    calls = []

    def fake_get(url, params=None, headers=None, timeout=None):
        calls.append({"params": params, "headers": headers})
        return FakeResponse({"bitcoin": {"usd": 1.0}})

    monkeypatch.setattr(coingecko_client, "COINGECKO_API_KEY", "cle-de-test")
    monkeypatch.setattr(coingecko_client.requests, "get", fake_get)

    result = coingecko_client.get_crypto_prices(["bitcoin", "ethereum"])

    assert len(calls) == 1                                    # un appel = un crédit
    assert calls[0]["params"]["ids"] == "bitcoin,ethereum"
    assert calls[0]["params"]["include_last_updated_at"] == "true"
    assert calls[0]["headers"] == {"x-cg-demo-api-key": "cle-de-test"}
    assert result == {"bitcoin": {"usd": 1.0}}


def test_cle_absente_leve_une_erreur(monkeypatch):
    monkeypatch.setattr(coingecko_client, "COINGECKO_API_KEY", None)
    with pytest.raises(RuntimeError):
        coingecko_client.get_crypto_prices(["bitcoin"])
