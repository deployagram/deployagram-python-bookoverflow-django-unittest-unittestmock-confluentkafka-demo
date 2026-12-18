import json

from confluent_kafka import Producer

TOPIC = "SuppliedSuggestionsTopic"


class PublishError(Exception):
    """Raised when Kafka does not confirm the message."""


class KafkaSuggestionPublisher:
    """Publishes each suggestion to the topic as JSON, keyed by the reader's email.

    Calling the publisher waits for Kafka to confirm the message, so a failed publish is an error in the request.
    The producer can be given, so a test can wrap it. Otherwise the publisher makes its own.
    """

    def __init__(self, bootstrap_servers: str, topic: str = TOPIC, timeout: float = 10, producer=None):
        self._producer = producer if producer is not None else Producer({"bootstrap.servers": bootstrap_servers})
        self._topic = topic
        self._timeout = timeout

    def __call__(self, message: dict) -> None:
        failures = []
        self._producer.produce(
            self._topic,
            key=message["email"].encode("utf-8"),
            value=json.dumps(message).encode("utf-8"),
            on_delivery=lambda error, _: failures.append(error) if error else None,
        )
        unsent = self._producer.flush(self._timeout)
        if unsent or failures:
            raise PublishError(f"Kafka did not confirm the message on {self._topic}")
