import json
from kafka import KafkaConsumer
from ...config import KAFKA_BOOTSTRAP_SERVER, KAFKA_TOPIC
from .database import insert_stock_price


consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVER,
    value_deserializer=lambda message: json.loads(message.decode("utf-8")),
    auto_offset_reset="earliest",
    group_id="postgres_writer"
)

print("En attente de messages...")

for message in consumer:
    print(message.value)

    insert_stock_price(message.value)

    print("Message enregistré dans PostgreSQL.\n")
