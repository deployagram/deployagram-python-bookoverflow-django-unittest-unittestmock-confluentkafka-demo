import os

import django
from django.test.utils import setup_test_environment

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bookoverflow_project.settings")
django.setup()
# What the Django test runner does: allows the "testserver" host that the test client sends.
setup_test_environment()
