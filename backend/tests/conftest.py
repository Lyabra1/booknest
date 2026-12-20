import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from alembic import command

# Тесты работают на отдельной базе: TEST_DATABASE_URL, например
# postgresql+psycopg://postgres:пароль@localhost:5432/booknest_test
TEST_URL = os.environ.get("TEST_DATABASE_URL")
if TEST_URL is None:
    pytest.exit("Задайте TEST_DATABASE_URL (отдельная пустая база для тестов)", returncode=2)
os.environ["DATABASE_URL"] = TEST_URL

from app.core.database import get_engine, get_sessionmaker
from app.main import app

TABLES = "loans, book_genres, books, genres, profiles, users, authors"


@pytest.fixture(scope="session", autouse=True)
def migrated_database() -> Iterator[None]:
    """Схему создаёт Alembic, как и в настоящей установке: так проверяются сами миграции."""
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    yield


@pytest.fixture(autouse=True)
def clean_tables(migrated_database: None) -> Iterator[None]:
    with get_engine().begin() as connection:
        connection.execute(text(f"TRUNCATE {TABLES} RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def make_user():
    """Создаёт читателя напрямую в базе (в API ЛР 7 пользователей нет) и возвращает его id."""

    def _make(index: int = 1) -> int:
        with get_sessionmaker()() as session:
            user_id = session.execute(
                text("INSERT INTO users (email, password_hash) VALUES (:e, 'x') RETURNING id"),
                {"e": f"reader{index}@booknest.kz"},
            ).scalar_one()
            session.commit()
            return user_id

    return _make
