from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Author, Book, Loan


class AuthorRepository:
    """Только запросы к базе: никаких правил предметной области."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def list_page(self, offset: int, limit: int) -> tuple[list[Author], int]:
        total = self._db.scalar(select(func.count(Author.id))) or 0
        items = self._db.scalars(select(Author).order_by(Author.id).offset(offset).limit(limit)).all()
        return list(items), total

    def get(self, author_id: int) -> Author | None:
        return self._db.get(Author, author_id)

    def add(self, author: Author) -> Author:
        self._db.add(author)
        self._db.flush()
        return author

    def delete(self, author: Author) -> None:
        self._db.delete(author)
        self._db.flush()

    def has_loans(self, author_id: int) -> bool:
        query = select(Loan.id).join(Book, Book.id == Loan.book_id).where(Book.author_id == author_id).limit(1)
        return self._db.scalar(query) is not None
