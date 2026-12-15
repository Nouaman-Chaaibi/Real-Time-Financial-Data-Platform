import time

from ...config import COIN_IDS
from ..producer.coingecko_client import get_coin_history
from ..consumer.database import insert_crypto_history

PAUSE_SECONDS = 2   # petite pause entre deux appels, par politesse envers l'API


def build_rows(coin_id: str, data: dict) -> list[tuple]:
    """
    Transforme la réponse de CoinGecko en lignes (coin_id, timestamp_s, prix, cap, volume).
    Les trois listes de la réponse ont la même forme : [timestamp_ms, valeur].
    """
    rows = []
    for (ts_ms, price), (_, cap), (_, volume) in zip(
        data["prices"], data["market_caps"], data["total_volumes"]
    ):
        rows.append((coin_id, int(ts_ms // 1000), price, cap, volume))
    return rows


if __name__ == "__main__":
    total = 0
    for coin_id in COIN_IDS:
        try:
            data = get_coin_history(coin_id, days=365)
            rows = build_rows(coin_id, data)
            insert_crypto_history(rows)
            total += len(rows)
            print(f"{coin_id} : {len(rows)} points")
        except Exception as e:
            print(f"{coin_id} : erreur -> {e}")
        time.sleep(PAUSE_SECONDS)

    print(f"Terminé : {total} points traités")
