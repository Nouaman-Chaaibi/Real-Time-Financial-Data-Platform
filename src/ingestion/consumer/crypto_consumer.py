import json

from kafka import KafkaConsumer

from ...config import KAFKA_BOOTSTRAP_SERVER, KAFKA_TOPIC_CRYPTO
from .database import insert_crypto_price

consumer = KafkaConsumer(
    KAFKA_TOPIC_CRYPTO,
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVER,
    group_id="crypto_postgres_writer",
    value_deserializer=lambda message: json.loads(message.decode("utf-8")),
    auto_offset_reset="earliest",
)

print("En attente de messages crypto...")

for message in consumer:
    insert_crypto_price(message.value)
    print(f"Enregistré : {message.value['coin_id']} @ {message.value['price_timestamp']}")
