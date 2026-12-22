import os
import sys

import pytest

# Base SQLite en mémoire, fixée avant l'import de l'application : la base
# réelle (SQL Server ou hospital.db) n'est jamais touchée par les tests.
os.environ["DATABASE_URL"] = "sqlite://"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app as flask_app  # noqa: E402


@pytest.fixture(scope="session")
def app():
    flask_app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    return flask_app


@pytest.fixture(scope="session")
def client(app):
    return app.test_client()
