
import os
import runpy
from pathlib import Path

import dotenv
import sqlalchemy
import pytest


DATABASE_FILE = (
    Path(__file__).resolve().parents[1] / "apps" / "database.py"
)


def run_database_module(monkeypatch, database_url):
    monkeypatch.setattr(
        dotenv,
        "load_dotenv",
        lambda **kwargs: None,
    )

    monkeypatch.setattr(
        sqlalchemy,
        "create_engine",
        lambda url, **kwargs: url,
    )

    if database_url is None:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    else:
        monkeypatch.setenv("DATABASE_URL", database_url)

    return runpy.run_path(str(DATABASE_FILE))


def test_missing_database_url_raises_error(monkeypatch):
    with pytest.raises(ValueError, match="DATABASE_URL is missing"):
        run_database_module(monkeypatch, None)


def test_postgres_url_is_normalized(monkeypatch):
    result = run_database_module(
        monkeypatch,
        "postgres://user:pass@localhost/testdb",
    )

    assert result["DATABASE_URL"] == (
        "postgresql+psycopg2://user:pass@localhost/testdb"
    )


def test_postgresql_psycopg_url_is_normalized(monkeypatch):
    result = run_database_module(
        monkeypatch,
        "postgresql+psycopg://user:pass@localhost/testdb",
    )

    assert result["DATABASE_URL"] == (
        "postgresql+psycopg2://user:pass@localhost/testdb"
    )


def test_get_db_yields_session_and_closes_it(monkeypatch):
    result = run_database_module(
        monkeypatch,
        "sqlite+pysqlite:///:memory:",
    )

    class FakeSession:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    fake_session = FakeSession()

    # Patch SessionLocal in get_db's actual global namespace.
    monkeypatch.setitem(
        result["get_db"].__globals__,
        "SessionLocal",
        lambda: fake_session,
    )

    db_generator = result["get_db"]()

    # Verify that the session is yielded.
    assert next(db_generator) is fake_session
    assert fake_session.closed is False

    # Finish the generator to execute the finally block.
    with pytest.raises(StopIteration):
        next(db_generator)

    # Verify that the session is closed.
    assert fake_session.closed is True
