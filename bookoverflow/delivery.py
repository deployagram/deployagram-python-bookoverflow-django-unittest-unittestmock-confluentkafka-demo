"""Where suggestions go. The view calls `publish`. Tests replace it with unittest.mock.patch.

The Kafka publisher is made on the first publish, so importing the application does not connect to Kafka.
"""

import os
from typing import Optional

from bookoverflow.kafka import KafkaSuggestionPublisher

_publisher: Optional[KafkaSuggestionPublisher] = None


def publish(message: dict) -> None:
    global _publisher
    if _publisher is None:
        _publisher = KafkaSuggestionPublisher(os.environ.get("KAFKA_BROKERS", "localhost:9092"))
    _publisher(message)
