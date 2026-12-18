from confluent_kafka import Producer
from deployagram_confluent_kafka import RecordingProducer
from deployagram_kafka import connect_kafka, disconnect_kafka
from deployagram_unittest import DeployagramTestCase, shared_environment

from bookoverflow.kafka import KafkaSuggestionPublisher
from tests.kafka_stack import KAFKA_NETWORK_BROKER, KafkaStack, read_first_message
from tests.support import BOOK, CALLEE, READER_EMAIL, deployagram_logger

stack = None
environment = None


def setUpModule():
    """Kafka, started once for this module and stopped after it. The Collector is attached to the Kafka network for the
    module, and detached before the network is removed."""
    global stack, environment
    environment = shared_environment()
    stack = KafkaStack().__enter__()
    try:
        connect_kafka(environment, network=stack.network.name, broker_address=KAFKA_NETWORK_BROKER)
    except BaseException:
        stack.__exit__(None, None, None)
        raise


def tearDownModule():
    try:
        disconnect_kafka(environment, network=stack.network.name)
    finally:
        stack.__exit__(None, None, None)


class KafkaPublishTest(DeployagramTestCase):
    deployagram_name = CALLEE
    deployagram_proxy = False

    def test_a_suggestion_is_published_to_kafka_as_json(self):
        producer = RecordingProducer(Producer({"bootstrap.servers": stack.bootstrap_servers}),
                                     deployagram_logger(), CALLEE)
        publisher = KafkaSuggestionPublisher(stack.bootstrap_servers, producer=producer)

        when_the_suggestion_is_published(publisher, {"email": READER_EMAIL, "suggestion": BOOK})

        then_the_topic_holds_the_suggestion()


def when_the_suggestion_is_published(publisher, message):
    publisher(message)


def then_the_topic_holds_the_suggestion():
    assert read_first_message(stack.bootstrap_servers) == {"email": READER_EMAIL, "suggestion": BOOK}
