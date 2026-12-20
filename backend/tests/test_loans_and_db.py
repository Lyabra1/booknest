from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import event

from app.core.database import get_engine, get_sessionmaker
from app.core.exceptions import ConflictError
from app.repositories.books import BookRepository
from app.repositories.loans import LoanRepository
from app.repositories.users import UserRepository
from app.schemas.loans import LoanCreate
from app.services.loans import LoanService
from tests.test_api import create_author, valid_book


def make_book(client: TestClient, copies: int = 1, **overrides: object) -> int:
    author_id = create_author(client)
    response = client.post("/api/v1/books", json=valid_book(author_id, copies_total=copies, **overrides))
    assert response.status_code == 201
    return response.json()["id"]


def test_issue_loan_then_conflicts(client: TestClient, make_user) -> None:
    book_id, first, second = make_book(client), make_user(1), make_user(2)
    created = client.post("/api/v1/loans", json={"book_id": book_id, "user_id": first})
    assert created.status_code == 201
    body = created.json()
    assert body["returned_at"] is None
    assert body["due_at"] == str(date.today() + timedelta(days=14))
    assert client.get(f"/api/v1/books/{book_id}").json()["available"] is False
    # единственный экземпляр на руках: другому читателю 409
    other = client.post("/api/v1/loans", json={"book_id": book_id, "user_id": second})
    assert other.status_code == 409
    assert "экземпляры" in other.json()["detail"]
    # тому же читателю 409 с другим сообщением
    again = client.post("/api/v1/loans", json={"book_id": book_id, "user_id": first})
    assert again.status_code == 409 and "уже держит" in again.json()["detail"]


def test_second_copy_can_be_issued_and_availability_follows(client: TestClient, make_user) -> None:
    book_id = make_book(client, copies=2)
    assert client.post("/api/v1/loans", json={"book_id": book_id, "user_id": make_user(1)}).status_code == 201
    assert client.get(f"/api/v1/books/{book_id}").json()["available"] is True
    assert client.post("/api/v1/loans", json={"book_id": book_id, "user_id": make_user(2)}).status_code == 201
    assert client.get(f"/api/v1/books/{book_id}").json()["available"] is False
    assert client.get("/api/v1/books", params={"available_only": "true"}).json()["total"] == 0


def test_loan_errors_404_409_422(client: TestClient, make_user) -> None:
    user_id = make_user()
    assert client.post("/api/v1/loans", json={"book_id": 999, "user_id": user_id}).status_code == 404
    book_id = make_book(client)
    assert client.post("/api/v1/loans", json={"book_id": book_id, "user_id": 999}).status_code == 404
    client.patch(f"/api/v1/books/{book_id}", json={"available": False})
    withdrawn = client.post("/api/v1/loans", json={"book_id": book_id, "user_id": user_id})
    assert withdrawn.status_code == 409 and "снята с выдачи" in withdrawn.json()["detail"]
    past = client.post("/api/v1/loans", json={"book_id": book_id, "user_id": user_id, "due_at": "2000-01-01"})
    assert past.status_code == 422


def test_concurrent_loans_give_only_one_copy(client: TestClient, make_user) -> None:
    """Восемь читателей одновременно берут единственный экземпляр: FOR UPDATE пропускает только одного."""
    book_id = make_book(client)
    users = [make_user(i) for i in range(1, 9)]

    def issue(user_id: int) -> str:
        with get_sessionmaker()() as db:
            service = LoanService(db, LoanRepository(db), BookRepository(db), UserRepository(db))
            try:
                service.issue(LoanCreate(book_id=book_id, user_id=user_id))
                return "ok"
            except ConflictError:
                return "conflict"

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(issue, users))
    assert results.count("ok") == 1 and results.count("conflict") == 7


def test_isbn_is_stored_without_hyphens_and_bad_isbn_is_422(client: TestClient) -> None:
    author_id = create_author(client)
    created = client.post("/api/v1/books", json=valid_book(author_id))
    assert created.json()["isbn"] == "9780306406157"
    # то же значение в другом написании считается дубликатом
    duplicate = client.post("/api/v1/books", json=valid_book(author_id, isbn="9780306406157", title="Другая"))
    assert duplicate.status_code == 409
    bad = client.post("/api/v1/books", json=valid_book(author_id, isbn="abc-def-ghi-jk"))
    assert bad.status_code == 422


def test_author_delete_rules(client: TestClient, make_user) -> None:
    book_id = make_book(client)
    author_id = client.get(f"/api/v1/books/{book_id}").json()["author_id"]
    client.post("/api/v1/loans", json={"book_id": book_id, "user_id": make_user()})
    blocked = client.delete(f"/api/v1/authors/{author_id}")
    assert blocked.status_code == 409  # есть история выдач
    assert client.delete(f"/api/v1/books/{book_id}").status_code == 409
    assert client.get(f"/api/v1/books/{book_id}").status_code == 200


def test_list_books_uses_constant_number_of_queries(client: TestClient) -> None:
    """Каталог из 25 книг: число SQL-запросов не зависит от числа книг (нет N+1)."""
    author_id = create_author(client)
    for index in range(25):
        isbn = f"97803064{index:05d}"[:13]
        assert client.post("/api/v1/books", json=valid_book(author_id, title=f"Книга {index}", isbn=isbn)).status_code == 201
    statements: list[str] = []

    def count(conn, cursor, statement, parameters, context, executemany) -> None:
        statements.append(statement)

    engine = get_engine()
    event.listen(engine, "before_cursor_execute", count)
    try:
        response = client.get("/api/v1/books", params={"size": 20})
    finally:
        event.remove(engine, "before_cursor_execute", count)
    assert response.status_code == 200 and len(response.json()["items"]) == 20
    assert len(statements) <= 3, statements  # count + книги + жанры одним запросом


def test_search_escapes_like_wildcards_and_filters_by_genre(client: TestClient) -> None:
    author_id = create_author(client)
    client.post("/api/v1/books", json=valid_book(author_id, title="100% правда", genre="Публицистика"))
    client.post("/api/v1/books", json=valid_book(author_id, title="Другая книга", isbn="978-0-14-032872-1"))
    found = client.get("/api/v1/books", params={"q": "100%"}).json()
    assert found["total"] == 1 and found["items"][0]["title"] == "100% правда"
    assert client.get("/api/v1/books", params={"genre": "публицистика"}).json()["total"] == 1
    assert client.get("/api/v1/books", params={"q": "9780306406157"}).json()["total"] == 1
