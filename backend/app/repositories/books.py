from __future__ import annotations

from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.authors import AuthorRepository
from app.schemas.books import BookCreate


class BookRepository:
    def __init__(self, authors: AuthorRepository) -> None:
        self._items: dict[int, dict] = {}
        self._next_id = 1
        self._authors = authors

    def list(self) -> list[dict]:
        return list(self._items.values())

    def get(self, book_id: int) -> dict:
        item = self._items.get(book_id)
        if item is None:
            raise NotFoundError("Книга не найдена")
        return item

    def _validate(self, data: dict, exclude_id: int | None = None) -> None:
        self._authors.get(data["author_id"])
        if any(
            item["id"] != exclude_id and item["isbn"] == data["isbn"]
            for item in self._items.values()
        ):
            raise ConflictError("Книга с таким ISBN уже существует")

    def create(self, data: BookCreate) -> dict:
        values = data.model_dump()
        self._validate(values)
        item = {"id": self._next_id, **values}
        self._items[self._next_id] = item
        self._next_id += 1
        return item

    def update(self, book_id: int, changes: dict) -> dict:
        current = self.get(book_id)
        values = {**current, **changes}
        self._validate(values, exclude_id=book_id)
        current.update(changes)
        return current

    def delete(self, book_id: int) -> None:
        self.get(book_id)
        del self._items[book_id]

    def by_author(self, author_id: int) -> list[dict]:
        self._authors.get(author_id)
        return [item for item in self._items.values() if item["author_id"] == author_id]
