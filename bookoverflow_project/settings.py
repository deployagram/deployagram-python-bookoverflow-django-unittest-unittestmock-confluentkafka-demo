"""Settings for BookOverflow. Nothing here is secret: the demo has no database, no users and no sessions."""

import os

SECRET_KEY = "demo-only-not-a-secret"
DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "host.docker.internal"]
INSTALLED_APPS = ["bookoverflow"]
MIDDLEWARE = [
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
]
ROOT_URLCONF = "bookoverflow_project.urls"
DATABASES = {}
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ClassicBooks, which BookOverflow calls for a random book.
CLASSIC_BOOKS_URL = os.environ.get("CLASSIC_BOOKS_URL", "http://localhost:9050")
