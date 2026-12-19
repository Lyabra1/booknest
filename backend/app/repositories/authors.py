from __future__ import annotations

from app.core.exceptions import NotFoundError
from app.schemas.authors import AuthorCreate


class AuthorRepository:
    def __init__(self) -> None:
        self._items: dict[int, dict] = {}
        self._next_id = 1

    def list(self) -> list[dict]:
        return list(self._items.values())

    def get(self, author_id: int) -> dict:
        item = self._items.get(author_id)
        if item is None:
            raise NotFoundError("Автор не найден")
        return item

    def create(self, data: AuthorCreate) -> dict:
        item = {"id": self._next_id, **data.model_dump()}
        self._items[self._next_id] = item
        self._next_id += 1
        return item

    def update(self, author_id: int, changes: dict) -> dict:
        current = self.get(author_id)
        current.update(changes)
        return current

    def delete(self, author_id: int) -> None:
        self.get(author_id)
        del self._items[author_id]
