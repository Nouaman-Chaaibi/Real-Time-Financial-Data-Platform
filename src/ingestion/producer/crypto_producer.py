import json
import time

from kafka import KafkaProducer

from .coingecko_client import get_crypto_prices
from ...config import (
    KAFKA_BOOTSTRAP_SERVER,
    KAFKA_TOPIC_CRYPTO,
    COIN_IDS,
    POLL_INTERVAL_SECONDS,
)

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVER,
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
)


def publish_crypto_prices():
    """
    Un appel CoinGecko, puis un message Kafka par monnaie.
    """
    data = get_crypto_prices(COIN_IDS)

    missing = [coin for coin in COIN_IDS if coin not in data]
    if missing:
        print(f"Monnaies absentes de la réponse : {missing}")

    sent = 0
    for coin_id, values in data.items():
        if values.get("usd") is None or values.get("last_updated_at") is None:
            continue  # donnée incomplète : on ne l'envoie pas

        message = {
            "coin_id": coin_id,
            "price_usd": values["usd"],
            "market_cap_usd": values.get("usd_market_cap"),
            "volume_24h_usd": values.get("usd_24h_vol"),
            "price_timestamp": values["last_updated_at"],
        }
        producer.send(KAFKA_TOPIC_CRYPTO, message)
        sent += 1

    producer.flush(timeout=10)
    print(f"{sent} messages envoyés dans Kafka (topic {KAFKA_TOPIC_CRYPTO})")


if __name__ == "__main__":
    while True:
        try:
            publish_crypto_prices()
        except Exception as e:
            print(f"Erreur : {e}")

        time.sleep(POLL_INTERVAL_SECONDS)
