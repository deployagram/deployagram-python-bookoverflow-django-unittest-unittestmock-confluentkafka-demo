from django.test import Client

from bookoverflow import delivery

CLASSIC_BOOKS_URL = "http://classicbooks:8080"

BOOK = {
    "name": "Refactoring",
    "edition": "1st",
    "format": "paperback",
    "authors": ["Fowler Martin", "Beck Kent"],
}

READER_EMAIL = "test@deployagram.com"


def bookoverflow_client() -> Client:
    """Given BookOverflow is running, in-process. Each suggestion goes to the publisher, which tests replace."""
    return Client()
