"""Starts Kafka in Docker, through Testcontainers. Once per test run, for the module that uses it."""

import json
import uuid

from confluent_kafka import Consumer
from testcontainers.community.kafka import KafkaContainer

from bookoverflow.kafka import TOPIC
from tests.support import READER_EMAIL

KAFKA_IMAGE = "confluentinc/cp-kafka:7.6.1"


class KafkaStack:
    def __init__(self):
        self.kafka = KafkaContainer(image=KAFKA_IMAGE)

    def __enter__(self):
        self.kafka.start()
        self.bootstrap_servers = self.kafka.get_bootstrap_server()
        return self

    def __exit__(self, *exc_info):
        self.kafka.stop()


def read_first_message(bootstrap_servers: str) -> dict:
    """Reads the first suggestion for READER_EMAIL from the topic, from the beginning."""
    consumer = Consumer({
        "bootstrap.servers": bootstrap_servers,
        "group.id": "bookoverflow-test-" + uuid.uuid4().hex,
        "auto.offset.reset": "earliest",
    })
    try:
        consumer.subscribe([TOPIC])
        for _ in range(60):
            record = consumer.poll(1)
            if record is None or record.error():
                continue
            message = json.loads(record.value().decode("utf-8"))
            if message["email"] == READER_EMAIL:
                return message
        raise AssertionError("no message was published")
    finally:
        consumer.close()
