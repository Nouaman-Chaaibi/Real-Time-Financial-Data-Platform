import json
import time
from itertools import groupby

from kafka import KafkaProducer

from ...config import KAFKA_BOOTSTRAP_SERVER, KAFKA_TOPIC_REPLAY
from ..consumer.database import get_connection

DAY_PAUSE_SECONDS = 1   # on rejoue 1 jour d'historique par seconde

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVER,
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
)


def load_history() -> list[tuple]:
    """
    Lit tout l'historique, trié du plus ancien au plus récent.
    """
    query = """
        SELECT coin_id, price_timestamp, price_usd, market_cap_usd, volume_usd
        FROM crypto_history
        ORDER BY price_timestamp, coin_id;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def replay():
    rows = load_history()
    print(f"{len(rows)} points à rejouer dans le topic {KAFKA_TOPIC_REPLAY}")

    sent = 0
    # On regroupe par jour (86400 s) : chaque groupe = les 20 monnaies d'une même journée
    for _, day_rows in groupby(rows, key=lambda row: row[1] // 86400):
        for coin_id, timestamp, price, market_cap, volume in day_rows:
            message = {
                "coin_id": coin_id,
                "price_usd": price,
                "market_cap_usd": market_cap,
                "volume_24h_usd": volume,       # même nom de champ que les messages en direct
                "price_timestamp": timestamp,
            }
            producer.send(KAFKA_TOPIC_REPLAY, message)
            sent += 1

        producer.flush(timeout=10)
        time.sleep(DAY_PAUSE_SECONDS)

    print(f"Replay terminé : {sent} messages envoyés")


if __name__ == "__main__":
    replay()
