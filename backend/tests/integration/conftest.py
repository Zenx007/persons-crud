import os
from pathlib import Path

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.engine import make_url

from config.env import get_settings
from src.infrastructure.database.session import get_engine, get_session_factory

BACKEND_DIR = Path(__file__).resolve().parents[2]


def _reset_caches() -> None:
    get_settings.cache_clear()
    get_engine.cache_clear()
    get_session_factory.cache_clear()


@pytest.fixture(scope="session", autouse=True)
def test_database():
    url = make_url(os.environ.get("TEST_DATABASE_URL") or get_settings().database_url)
    if not url.database.endswith("_test"):
        url = url.set(database=f"{url.database}_test")

    admin_dsn = url.set(drivername="postgresql", database="postgres").render_as_string(
        hide_password=False
    )
    try:
        with psycopg.connect(admin_dsn, autocommit=True, connect_timeout=3) as conn:
            exists = conn.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s", (url.database,)
            ).fetchone()
            if not exists:
                conn.execute(f'CREATE DATABASE "{url.database}"')
    except psycopg.OperationalError as exc:
        pytest.skip(f"PostgreSQL indisponível para testes de integração: {exc}")

    os.environ["DATABASE_URL"] = url.render_as_string(hide_password=False)
    _reset_caches()

    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")
    yield
    get_engine().dispose()


@pytest.fixture(autouse=True)
def clean_tables(test_database):
    with get_engine().begin() as conn:
        conn.execute(text("TRUNCATE TABLE persons RESTART IDENTITY"))
