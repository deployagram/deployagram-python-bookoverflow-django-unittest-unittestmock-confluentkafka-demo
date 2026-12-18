import json
from unittest import mock

from deployagram_unittest import DeployagramTestCase
from deployagram_unittest_mock import RecordingMock

from tests.support import BOOK, CALLEE, CLASSIC_BOOKS_URL, READER_EMAIL, ask_bookoverflow, deployagram_logger


class SuggestionTest(DeployagramTestCase):
    """Given BookOverflow is running in-process. ClassicBooks is replaced with a mock that records its calls as BookOverflow -> ClassicBooks."""

    deployagram_name = CALLEE
    deployagram_proxy = False

    def setUp(self):
        super().setUp()
        self.logger = deployagram_logger()
        self.classic_books = RecordingMock(self.logger, caller=CALLEE, callee="ClassicBooks")

    def test_a_reader_gets_a_book_and_the_suggestion_is_published(self):
        published = []
        classic_books = given_classic_books_has_a_book(self.classic_books)

        with mock.patch("bookoverflow.delivery.publish", side_effect=published.append), classic_books:
            response = when_a_reader_asks_for_a_suggestion(self.logger)

        then_the_reader_gets_the_book(response)
        then_the_suggestion_is_published(published)

    def test_a_request_without_an_email_is_rejected(self):
        published = []

        with mock.patch("bookoverflow.delivery.publish", side_effect=published.append):
            response = when_a_reader_asks_without_an_email(self.logger)

        then_the_request_is_bad_request(response)
        then_nothing_is_published(published)

    def test_a_classic_books_error_is_reported_and_nothing_is_published(self):
        published = []
        classic_books = given_classic_books_fails(self.classic_books)

        with mock.patch("bookoverflow.delivery.publish", side_effect=published.append), classic_books:
            response = when_a_reader_asks_for_a_suggestion(self.logger)

        then_the_server_reports_an_error(response)
        then_nothing_is_published(published)


def given_classic_books_has_a_book(classic_books: RecordingMock):
    """The client function that BookOverflow calls is replaced, so the answer is the book, as JSON."""
    return mock.patch("bookoverflow.classic_books.requests.get",
                      side_effect=classic_books.responder("GET", CLASSIC_BOOKS_URL + "/ClassicBooks/random",
                                                          json_body=BOOK))


def given_classic_books_fails(classic_books: RecordingMock):
    return mock.patch("bookoverflow.classic_books.requests.get",
                      side_effect=classic_books.responder("GET", CLASSIC_BOOKS_URL + "/ClassicBooks/random",
                                                          status=503))


def when_a_reader_asks_for_a_suggestion(logger):
    return ask_bookoverflow(logger, query={"email": READER_EMAIL}, accept="application/json")


def when_a_reader_asks_without_an_email(logger):
    return ask_bookoverflow(logger, accept="application/json")


def then_the_reader_gets_the_book(response):
    assert response.status_code == 200
    assert json.loads(response.content) == BOOK


def then_the_suggestion_is_published(published):
    assert published == [{"email": READER_EMAIL, "suggestion": BOOK}]


def then_the_request_is_bad_request(response):
    assert response.status_code == 400


def then_the_server_reports_an_error(response):
    assert response.status_code == 500


def then_nothing_is_published(published):
    assert published == []
