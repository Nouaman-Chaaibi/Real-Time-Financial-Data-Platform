import requests

from ...config import COINGECKO_API_KEY, COINGECKO_BASE_URL, COIN_IDS


def _headers() -> dict:
    if not COINGECKO_API_KEY:
        raise RuntimeError("COINGECKO_API_KEY est absente du fichier .env")
    return {"x-cg-demo-api-key": COINGECKO_API_KEY}


def get_crypto_prices(coin_ids: list[str]) -> dict:
    """
    Prix actuels de plusieurs monnaies en UN SEUL appel (1 crédit).
    """
    response = requests.get(
        f"{COINGECKO_BASE_URL}/simple/price",
        params={
            "ids": ",".join(coin_ids),
            "vs_currencies": "usd",
            "include_market_cap": "true",
            "include_24hr_vol": "true",
            "include_last_updated_at": "true",
        },
        headers=_headers(),
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def get_coin_history(coin_id: str, days: int = 365) -> dict:
    """
    Historique journalier d'une monnaie (prix, capitalisation, volume).
    """
    response = requests.get(
        f"{COINGECKO_BASE_URL}/coins/{coin_id}/market_chart",
        params={"vs_currency": "usd", "days": days, "interval": "daily"},
        headers=_headers(),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    data = get_crypto_prices(COIN_IDS)
    print(f"{len(data)} monnaies reçues sur {len(COIN_IDS)} demandées")
    print(data.get("bitcoin"))
