import requests

from ...config import FINNHUB_API_KEY, FINNHUB_BASE_URL


def get_stock_price(symbol: str) -> dict:
    """
    Récupère le prix actuel d'une action depuis Finnhub.
    """

    url = f"{FINNHUB_BASE_URL}/quote"

    params = {
        "symbol": symbol,
        "token": FINNHUB_API_KEY,
    }

    response = requests.get(url, params=params)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":
    data = get_stock_price("AAPL")
    print(data)
