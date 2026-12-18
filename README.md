# Deployagram Python BookOverflow Demo (Django, unittest, unittest.mock, confluent-kafka)

A Django HTTP service with a unittest suite. BookOverflow asks ClassicBooks for a book over HTTP with `requests`,
publishes the suggestion for the reader to Kafka as a JSON message with confluent-kafka, and returns the book.

## What it does

```
GET /BookOverflow/suggestion?email=test@deployagram.com
Accept: application/json
```

* It calls `GET /ClassicBooks/random` with `requests`, with `Accept: application/json`.
* It publishes `{ "email": ..., "suggestion": {...} }` to `SuppliedSuggestionsTopic` as JSON, keyed by the email, and waits
  for Kafka to confirm the message.
* It responds with the book (`200`). A missing `email` gets `400`. A ClassicBooks error gets `500`, and nothing is published.

The tests run the application in-process with the Django test client. They replace `requests.get` with `unittest.mock`, and
replace the publisher with a mock. One test starts Kafka in Docker, through Testcontainers, and reads the message back.

## Tech

* Python 3.13, Django 5.2 (no database), `requests`, `unittest` and `unittest.mock`
* confluent-kafka for the producer and the test's consumer, Testcontainers for Kafka (`cp-kafka:7.6.1`). Docker must be running

## Project layout

```
bookoverflow/
    classic_books.py  calls ClassicBooks for a random book
    delivery.py       the publish function the view calls (the Kafka publisher, made on first use)
    kafka.py          publishes each suggestion to Kafka as JSON, keyed by the email
    views.py          GET /BookOverflow/suggestion
bookoverflow_project/
    settings.py       settings, with ClassicBooks' URL from the environment
    urls.py           the one route
    wsgi.py           the WSGI application
tests/
    __init__.py       sets up Django for the tests
    support.py        the book and address the tests use, and the client
    test_suggestion.py     service tests: the book, the publish, and the 400 and 500 responses
    kafka_stack.py         the Testcontainers set-up for Kafka, and the test's reader
    test_kafka_publish.py  the suggestion is read back from the topic as JSON
```

## Run the application

It needs Kafka, and a ClassicBooks service to call. The settings come from the environment: `KAFKA_BROKERS` (default
`localhost:9092`) and `CLASSIC_BOOKS_URL` (default `http://localhost:9050`).

```bash
.venv/bin/python manage.py runserver 127.0.0.1:8082
```

## Run the tests

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest
```

## License Files

You will need to obtain a license to be able to use Deployagram. This can be done through the deployagram.com site.
