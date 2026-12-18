import unittest

from bookoverflow.kafka import KafkaSuggestionPublisher
from tests.kafka_stack import KafkaStack, read_first_message
from tests.support import BOOK, READER_EMAIL

stack = None


def setUpModule():
    """Kafka, started once for this module and stopped after it, even when a test fails."""
    global stack
    stack = KafkaStack().__enter__()


def tearDownModule():
    stack.__exit__(None, None, None)


class KafkaPublishTest(unittest.TestCase):
    def test_a_suggestion_is_published_to_kafka_as_json(self):
        publisher = KafkaSuggestionPublisher(stack.bootstrap_servers)

        when_the_suggestion_is_published(publisher, {"email": READER_EMAIL, "suggestion": BOOK})

        then_the_topic_holds_the_suggestion()


def when_the_suggestion_is_published(publisher, message):
    publisher(message)


def then_the_topic_holds_the_suggestion():
    assert read_first_message(stack.bootstrap_servers) == {"email": READER_EMAIL, "suggestion": BOOK}
