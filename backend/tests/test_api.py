from fastapi.testclient import TestClient


def create_author(client: TestClient) -> int:
    response = client.post("/api/v1/authors", json={"name": "Александр Пушкин"})
    assert response.status_code == 201
    return response.json()["id"]


def valid_book(author_id: int, **overrides: object) -> dict:
    data = {
        "title": "Евгений Онегин",
        "author_id": author_id,
        "year": 1833,
        "isbn": "978-0-306-40615-7",
        "genre": "Роман",
        "available": True,
    }
    data.update(overrides)
    return data


def test_health_and_request_logging(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "X-Process-Time-ms" in response.headers


def test_book_crud_and_required_status_codes(client: TestClient) -> None:
    author_id = create_author(client)
    created = client.post("/api/v1/books", json=valid_book(author_id))
    assert created.status_code == 201
    book_id = created.json()["id"]
    assert client.get(f"/api/v1/books/{book_id}").status_code == 200
    deleted = client.delete(f"/api/v1/books/{book_id}")
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get(f"/api/v1/books/{book_id}").status_code == 404


def test_duplicate_isbn_returns_409(client: TestClient) -> None:
    author_id = create_author(client)
    assert client.post("/api/v1/books", json=valid_book(author_id)).status_code == 201
    duplicate = valid_book(author_id, title="Другое название")
    assert client.post("/api/v1/books", json=duplicate).status_code == 409


def test_pydantic_validation_returns_422(client: TestClient) -> None:
    author_id = create_author(client)
    response = client.post("/api/v1/books", json=valid_book(author_id, year="давно"))
    assert response.status_code == 422
    assert any(error["loc"][-1] == "year" for error in response.json()["detail"])


def test_book_patch_changes_only_sent_fields(client: TestClient) -> None:
    author_id = create_author(client)
    book_id = client.post("/api/v1/books", json=valid_book(author_id)).json()["id"]
    response = client.patch(f"/api/v1/books/{book_id}", json={"available": False})
    assert response.status_code == 200
    assert response.json()["available"] is False
    assert response.json()["title"] == "Евгений Онегин"


def test_book_filters_sort_and_pagination(client: TestClient) -> None:
    author_id = create_author(client)
    client.post("/api/v1/books", json=valid_book(author_id))
    client.post(
        "/api/v1/books",
        json=valid_book(
            author_id,
            title="Капитанская дочка",
            isbn="978-0-14-032872-1",
            year=1836,
            genre="История",
            available=False,
        ),
    )
    response = client.get(
        "/api/v1/books",
        params={"q": "капитан", "genre": "История", "available_only": "false", "page": 1, "size": 1},
    )
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["title"] == "Капитанская дочка"
    page = client.get("/api/v1/books", params={"page": 2, "size": 1}).json()
    assert page["page"] == 2 and page["size"] == 1 and len(page["items"]) == 1


def test_authors_crud_and_nested_books(client: TestClient) -> None:
    author_id = create_author(client)
    client.post("/api/v1/books", json=valid_book(author_id))
    books = client.get(f"/api/v1/authors/{author_id}/books")
    assert books.status_code == 200
    assert books.json()["total"] == 1
    assert client.patch(f"/api/v1/authors/{author_id}", json={"name": "А. С. Пушкин"}).status_code == 200
    assert client.get("/api/v1/authors").json()["total"] == 1
    assert client.delete(f"/api/v1/authors/{author_id}").status_code == 204


def test_author_and_book_not_found(client: TestClient) -> None:
    assert client.get("/api/v1/authors/777").status_code == 404
    assert client.get("/api/v1/books/777").status_code == 404
    assert client.delete("/api/v1/authors/777").status_code == 404
    assert client.delete("/api/v1/books/777").status_code == 404
    assert client.get("/api/v1/authors/777/books").status_code == 404


def test_empty_and_null_patch_are_rejected(client: TestClient) -> None:
    author_id = create_author(client)
    book_id = client.post("/api/v1/books", json=valid_book(author_id)).json()["id"]
    assert client.patch(f"/api/v1/books/{book_id}", json={}).status_code == 422
    assert client.patch(f"/api/v1/books/{book_id}", json={"title": None}).status_code == 422
    assert client.patch(f"/api/v1/authors/{author_id}", json={}).status_code == 422
    assert client.patch(f"/api/v1/authors/{author_id}", json={"name": None}).status_code == 422


def test_author_and_book_pagination(client: TestClient) -> None:
    create_author(client)
    client.post("/api/v1/authors", json={"name": "Лев Толстой"})
    response = client.get("/api/v1/authors", params={"page": 2, "size": 1})
    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert len(response.json()["items"]) == 1


def test_openapi_documents_all_routes_and_responses(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    expected = {
        "/api/v1/books",
        "/api/v1/books/{book_id}",
        "/api/v1/authors",
        "/api/v1/authors/{author_id}",
        "/api/v1/authors/{author_id}/books",
        "/health",
    }
    assert expected.issubset(schema["paths"].keys())
    for path in expected:
        for operation in schema["paths"][path].values():
            assert "summary" in operation
            assert "responses" in operation


def test_missing_author_and_book_patch_errors(client: TestClient) -> None:
    assert client.post("/api/v1/books", json=valid_book(999)).status_code == 404
    author_id = create_author(client)
    first_id = client.post("/api/v1/books", json=valid_book(author_id)).json()["id"]
    second_id = client.post(
        "/api/v1/books",
        json=valid_book(author_id, title="Капитанская дочка", isbn="978-0-14-032872-1"),
    ).json()["id"]
    assert client.patch("/api/v1/books/999", json={"title": "Нет"}).status_code == 404
    assert client.patch(
        f"/api/v1/books/{second_id}",
        json={"isbn": "978-0-306-40615-7"},
    ).status_code == 409
    assert client.patch("/api/v1/authors/999", json={"name": "Нет автора"}).status_code == 404
    assert client.patch(f"/api/v1/books/{first_id}", json={"title": "   "}).status_code == 422
    assert client.post("/api/v1/authors", json={"name": "   "}).status_code == 422


def test_available_filter_and_numeric_sort(client: TestClient) -> None:
    author_id = create_author(client)
    client.post("/api/v1/books", json=valid_book(author_id, year=1833))
    client.post(
        "/api/v1/books",
        json=valid_book(
            author_id,
            title="Капитанская дочка",
            isbn="978-0-14-032872-1",
            year=1836,
            available=False,
        ),
    )
    response = client.get("/api/v1/books", params={"available_only": "true", "sort": "year"})
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["year"] == 1833


def test_text_field_validators_reject_whitespace(client: TestClient) -> None:
    author_id = create_author(client)
    assert client.patch(f"/api/v1/authors/{author_id}", json={"name": "   "}).status_code == 422
    assert client.post(
        "/api/v1/books",
        json=valid_book(author_id, genre="   "),
    ).status_code == 422
