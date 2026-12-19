from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core.dependencies import author_repository, book_repository
from app.main import app


@pytest.fixture(autouse=True)
def clean_repositories() -> Iterator[None]:
    author_repository._items.clear()
    author_repository._next_id = 1
    book_repository._items.clear()
    book_repository._next_id = 1
    yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
