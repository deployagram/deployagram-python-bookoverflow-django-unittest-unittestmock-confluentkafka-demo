import json
import unittest
from unittest import mock

from tests.support import BOOK, CLASSIC_BOOKS_URL, READER_EMAIL, bookoverflow_client


class SuggestionTest(unittest.TestCase):
    def test_a_reader_gets_a_book_and_the_suggestion_is_published(self):
        published = []
        classic_books = given_classic_books_has_a_book()

        with mock.patch("bookoverflow.delivery.publish", side_effect=published.append), classic_books:
            response = when_a_reader_asks_for_a_suggestion()

        then_the_reader_gets_the_book(response)
        then_the_suggestion_is_published(published)

    def test_a_request_without_an_email_is_rejected(self):
        published = []

        with mock.patch("bookoverflow.delivery.publish", side_effect=published.append):
            response = when_a_reader_asks_without_an_email()

        then_the_request_is_bad_request(response)
        then_nothing_is_published(published)

    def test_a_classic_books_error_is_reported_and_nothing_is_published(self):
        published = []
        classic_books = given_classic_books_fails()

        with mock.patch("bookoverflow.delivery.publish", side_effect=published.append), classic_books:
            response = when_a_reader_asks_for_a_suggestion()

        then_the_server_reports_an_error(response)
        then_nothing_is_published(published)


def given_classic_books_has_a_book():
    """A patch of requests.get that answers the ClassicBooks call with the book, as JSON."""
    answer = mock.Mock(status_code=200)
    answer.json.return_value = BOOK
    answer.raise_for_status.return_value = None
    return mock.patch("bookoverflow.classic_books.requests.get", return_value=answer, autospec=False)


def given_classic_books_fails():
    answer = mock.Mock(status_code=503)
    answer.raise_for_status.side_effect = Exception("503 Server Error")
    return mock.patch("bookoverflow.classic_books.requests.get", return_value=answer)


def when_a_reader_asks_for_a_suggestion():
    return bookoverflow_client().get(
        "/BookOverflow/suggestion", {"email": READER_EMAIL}, HTTP_ACCEPT="application/json"
    )


def when_a_reader_asks_without_an_email():
    return bookoverflow_client().get("/BookOverflow/suggestion", HTTP_ACCEPT="application/json")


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
