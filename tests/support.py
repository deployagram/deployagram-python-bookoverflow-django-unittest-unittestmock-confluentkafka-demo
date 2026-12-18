from urllib.parse import urlencode

from django.test import Client

from deployagram_core import Response, record_request, record_response
from deployagram_unittest import shared_environment

CLASSIC_BOOKS_URL = "http://classicbooks:8080"

BOOK = {
    "name": "Refactoring",
    "edition": "1st",
    "format": "paperback",
    "authors": ["Fowler Martin", "Beck Kent"],
}

READER_EMAIL = "test@deployagram.com"

# The reader's caller name is namespaced, as DEMOS/AGENTS.md asks for BookOverflow's tests. BookOverflow is the callee.
CALLER = "ORG_ctm_01m1q5r0gwedsnynkkgtwywrxj:AliceA"
CALLEE = "BookOverflow"


def deployagram_logger():
    return shared_environment().logger_client()


def bookoverflow_client() -> Client:
    """Given BookOverflow is running, in-process. Each suggestion goes to the publisher, which tests replace."""
    return Client()


def ask_bookoverflow(logger, *, query=None, accept=None):
    """When a reader asks BookOverflow for a suggestion. The request and its response are recorded on the Collector.

    The Django test client does not use the HTTP client that Deployagram's core records from, so the test records the
    request before it is made, and the response after it returns.
    """
    url = "http://bookoverflow/BookOverflow/suggestion" + ("?" + urlencode(query) if query else "")
    headers = {"Accept": accept} if accept else None
    record_request(logger, caller=CALLER, callee=CALLEE, url=url, method="GET", headers=headers)
    extra = {"HTTP_ACCEPT": accept} if accept else {}
    response = bookoverflow_client().get("/BookOverflow/suggestion", query or {}, **extra)
    record_response(logger, caller=CALLER, callee=CALLEE, method="GET",
                    response=Response(response.status_code, dict(response.headers), response.content.decode("utf-8")))
    return response
