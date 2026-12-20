from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import Page, PaginationParams, make_page
from app.core.transaction import committed
from app.models import Book
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.repositories.genres import GenreRepository
from app.schemas.books import BookCreate, BookRead


def to_read(book: Book, on_loan: int) -> BookRead:
    """Доступность считается, а не хранится: книга не снята с выдачи и есть свободный экземпляр."""
    return BookRead(
        id=book.id,
        title=book.title,
        author_id=book.author_id,
        year=book.year,
        isbn=book.isbn,
        genre=", ".join(genre.name for genre in book.genres),
        available=not book.is_withdrawn and book.copies_total > on_loan,
        copies_total=book.copies_total,
    )


DUPLICATE_ISBN = "Книга с таким ISBN уже существует"


class BookService:
    """Правила предметной области и управление транзакцией. SQL здесь нет, он в репозиториях."""

    def __init__(
        self, db: Session, books: BookRepository, authors: AuthorRepository, genres: GenreRepository
    ) -> None:
        self._db = db
        self._books = books
        self._authors = authors
        self._genres = genres

    def list(
        self, pagination: PaginationParams, q: str | None, genre: str | None, available_only: bool, sort: str
    ) -> Page[BookRead]:
        rows, total = self._books.search(
            q=q, genre=genre, available_only=available_only, sort=sort, offset=pagination.offset, limit=pagination.size
        )
        return make_page([to_read(book, on_loan) for book, on_loan in rows], total, pagination)

    def list_by_author(self, author_id: int, pagination: PaginationParams) -> Page[BookRead]:
        if self._authors.get(author_id) is None:
            raise NotFoundError("Автор не найден")
        rows, total = self._books.search(
            q=None, genre=None, available_only=False, sort="title",
            offset=pagination.offset, limit=pagination.size, author_id=author_id,
        )
        return make_page([to_read(book, on_loan) for book, on_loan in rows], total, pagination)

    def get(self, book_id: int) -> BookRead:
        row = self._books.get(book_id)
        if row is None:
            raise NotFoundError("Книга не найдена")
        return to_read(*row)

    def create(self, data: BookCreate) -> BookRead:
        if self._authors.get(data.author_id) is None:
            raise NotFoundError("Автор не найден")
        if self._books.isbn_exists(data.isbn):
            raise ConflictError("Книга с таким ISBN уже существует")
        book = Book(
            title=data.title, author_id=data.author_id, year=data.year, isbn=data.isbn,
            copies_total=data.copies_total, is_withdrawn=not data.available,
            genres=[self._genres.get_or_create(data.genre)],
        )
        with committed(self._db, DUPLICATE_ISBN):
            self._books.add(book)
        return to_read(book, 0)

    def update(self, book_id: int, changes: dict) -> BookRead:
        row = self._books.get(book_id)
        if row is None:
            raise NotFoundError("Книга не найдена")
        book = row[0]
        if "author_id" in changes and self._authors.get(changes["author_id"]) is None:
            raise NotFoundError("Автор не найден")
        if "isbn" in changes and self._books.isbn_exists(changes["isbn"], exclude_id=book_id):
            raise ConflictError("Книга с таким ISBN уже существует")
        with committed(self._db, DUPLICATE_ISBN):
            for field in ("title", "author_id", "year", "isbn", "copies_total"):
                if field in changes:
                    setattr(book, field, changes[field])
            if "available" in changes:
                book.is_withdrawn = not changes["available"]
            if "genre" in changes:
                book.genres = [self._genres.get_or_create(changes["genre"])]
        return to_read(book, row[1])

    def delete(self, book_id: int) -> None:
        row = self._books.get(book_id)
        if row is None:
            raise NotFoundError("Книга не найдена")
        with committed(self._db, "У книги есть история выдач, удалить её нельзя"):
            self._books.delete(row[0])
