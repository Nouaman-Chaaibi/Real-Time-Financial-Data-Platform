import json
import time
from kafka import KafkaProducer
from kafka.errors import KafkaError, KafkaTimeoutError

from .api_client import get_stock_price
from ...config import KAFKA_BOOTSTRAP_SERVER, KAFKA_TOPIC
from ...config import STOCK_SYMBOLS


producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVER,
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),)


def publish_stock_price(symbol: str):
    """
    Récupère le prix d'une action puis l'envoie dans Kafka.
    """

    data = get_stock_price(symbol)

    formatted_data = {
        "symbol": symbol,
        "current_price": data["c"],
        "open_price": data["o"],
        "high_price": data["h"],
        "low_price": data["l"],
        "previous_close": data["pc"],
        "change_value": data["d"],
        "change_percent": data["dp"],
        "market_timestamp": data["t"],
    }

    try:
        producer.send(KAFKA_TOPIC, formatted_data)
        producer.flush(timeout=5)
    except (KafkaTimeoutError, KafkaError) as exc:
        print(f"Impossible d'envoyer le message vers Kafka : {exc}")
        return

    print(f"Message envoyé dans Kafka : {formatted_data}")


if __name__ == "__main__":
    while True:
        try:
            for symbol in STOCK_SYMBOLS:
                publish_stock_price(symbol)
        except Exception as e:
            print(f"Erreur : {e}")

        time.sleep(5)
