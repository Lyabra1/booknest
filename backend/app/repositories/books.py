from sqlalchemy import ColumnElement, Select, delete, func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Book, Genre, Loan, book_genres

# Сколько экземпляров сейчас на руках: коррелированный подзапрос, выполняется внутри одного SELECT.
ON_LOAN = (
    select(func.count(Loan.id))
    .where(Loan.book_id == Book.id, Loan.returned_at.is_(None))
    .correlate(Book)
    .scalar_subquery()
)
# Первый по алфавиту жанр книги: по нему сортируем, потому что у книги может быть несколько жанров.
GENRE_SORT = (
    select(func.min(func.lower(Genre.name)))
    .join(book_genres, book_genres.c.genre_id == Genre.id)
    .where(book_genres.c.book_id == Book.id)
    .correlate(Book)
    .scalar_subquery()
)
SORT_COLUMNS = {"title": func.lower(Book.title), "year": Book.year, "genre": GENRE_SORT}


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class BookRepository:
    """Только запросы к базе. Жанры подгружаются одним дополнительным запросом (selectinload), а не по одному на книгу."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def _rows(self) -> Select[tuple[Book, int]]:
        return select(Book, ON_LOAN.label("on_loan")).options(selectinload(Book.genres))

    def search(
        self,
        *,
        q: str | None,
        genre: str | None,
        available_only: bool,
        sort: str,
        offset: int,
        limit: int,
        author_id: int | None = None,
    ) -> tuple[list[tuple[Book, int]], int]:
        filters: list[ColumnElement[bool]] = []
        if author_id is not None:
            filters.append(Book.author_id == author_id)
        if q:
            pattern = f"%{_escape_like(q)}%"
            condition = Book.title.ilike(pattern, escape="\\")
            digits = q.replace("-", "").replace(" ", "")
            if digits:
                condition = condition | Book.isbn.ilike(f"%{_escape_like(digits)}%", escape="\\")
            filters.append(condition)
        if genre:
            filters.append(Book.genres.any(func.lower(Genre.name) == genre.lower()))
        if available_only:
            filters.append(Book.is_withdrawn.is_(False) & (Book.copies_total > ON_LOAN))

        total = self._db.scalar(select(func.count(Book.id)).where(*filters)) or 0
        query = self._rows().where(*filters).order_by(SORT_COLUMNS[sort], Book.id).offset(offset).limit(limit)
        rows = [(row[0], row[1]) for row in self._db.execute(query)]
        return rows, total

    def get(self, book_id: int) -> tuple[Book, int] | None:
        row = self._db.execute(self._rows().where(Book.id == book_id)).first()
        return None if row is None else (row[0], row[1])

    def get_for_update(self, book_id: int) -> Book | None:
        """SELECT ... FOR UPDATE: строка книги блокируется до конца транзакции, параллельные выдачи ждут."""
        return self._db.scalar(select(Book).where(Book.id == book_id).with_for_update())

    def isbn_exists(self, isbn: str, exclude_id: int | None = None) -> bool:
        query = select(Book.id).where(Book.isbn == isbn)
        if exclude_id is not None:
            query = query.where(Book.id != exclude_id)
        return self._db.scalar(query.limit(1)) is not None

    def add(self, book: Book) -> Book:
        self._db.add(book)
        self._db.flush()
        return book

    def delete(self, book: Book) -> None:
        self._db.delete(book)
        self._db.flush()

    def delete_by_author(self, author_id: int) -> None:
        ids = select(Book.id).where(Book.author_id == author_id)
        self._db.execute(delete(book_genres).where(book_genres.c.book_id.in_(ids)))
        self._db.execute(delete(Book).where(Book.author_id == author_id))
