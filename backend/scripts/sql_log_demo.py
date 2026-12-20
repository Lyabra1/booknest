"""Сравнение числа SQL-запросов для каталога из 20 книг: наивный код (N+1) и код репозитория.

Запуск (из папки backend, база с данными из db/seed.sql):
    python -m scripts.sql_log_demo
"""

from sqlalchemy import event, func, select

from app.core.database import get_engine, get_sessionmaker
from app.models import Book, Loan
from app.repositories.books import BookRepository

SIZE = 20


def count_statements(action) -> list[str]:
    statements: list[str] = []

    def collect(conn, cursor, statement, parameters, context, executemany) -> None:
        statements.append(" ".join(statement.split()))

    engine = get_engine()
    event.listen(engine, "before_cursor_execute", collect)
    try:
        action()
    finally:
        event.remove(engine, "before_cursor_execute", collect)
    return statements


def naive() -> None:
    """Так писать не надо: жанры и выдачи запрашиваются отдельным запросом для каждой книги."""
    with get_sessionmaker()() as db:
        for book in db.scalars(select(Book).order_by(Book.title).limit(SIZE)):
            _ = [genre.name for genre in book.genres]  # ленивая загрузка: один запрос на книгу
            db.scalar(select(func.count(Loan.id)).where(Loan.book_id == book.id, Loan.returned_at.is_(None)))


def with_repository() -> None:
    with get_sessionmaker()() as db:
        BookRepository(db).search(q=None, genre=None, available_only=False, sort="title", offset=0, limit=SIZE)


if __name__ == "__main__":
    for title, action in (("ДО: наивная загрузка", naive), ("ПОСЛЕ: BookRepository.search", with_repository)):
        statements = count_statements(action)
        print(f"{title}: {len(statements)} SQL-запросов")
        for statement in statements[:3]:
            print("   ", statement[:150])
        if len(statements) > 3:
            print(f"    ... и ещё {len(statements) - 3}")
