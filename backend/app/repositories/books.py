from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.authors import AuthorRepository
from app.schemas.books import BookCreate, BookUpdate


class BookRepository:
    def __init__(self, authors: AuthorRepository):
        self._books: dict[int, dict] = {}
        self._next_id = 1
        self._authors = authors

    def get_all(self) -> list[dict]:
        return list(self._books.values())

    def get_by_id(self, book_id: int) -> dict:
        book = self._books.get(book_id)
        if book is None:
            raise NotFoundError("Книга не найдена")
        return book

    def create(self, data: BookCreate) -> dict:
        self._authors.get_by_id(data.author_id)

        if any(
            book["title"].casefold() == data.title.casefold()
            and book["author_id"] == data.author_id
            for book in self._books.values()
        ):
            raise ConflictError("Такая книга этого автора уже существует")

        book = {
            "id": self._next_id,
            **data.model_dump()
        }
        self._books[self._next_id] = book
        self._next_id += 1
        return book

    def update(self, book_id: int, data: BookUpdate) -> dict:
        self.get_by_id(book_id)
        self._authors.get_by_id(data.author_id)

        if any(
            item["id"] != book_id
            and item["title"].casefold() == data.title.casefold()
            and item["author_id"] == data.author_id
            for item in self._books.values()
        ):
            raise ConflictError("Такая книга этого автора уже существует")

        book = {
            "id": book_id,
            **data.model_dump()
        }
        self._books[book_id] = book
        return book

    def delete(self, book_id: int) -> None:
        self.get_by_id(book_id)
        del self._books[book_id]

    def has_author(self, author_id: int) -> bool:
        return any(
            book["author_id"] == author_id
            for book in self._books.values()
        )