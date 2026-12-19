from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.dependencies import get_book_repository
from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import Page, PaginationParams, paginate
from app.repositories.books import BookRepository
from app.schemas.books import BookCreate, BookRead, BookSort, BookUpdate

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("", response_model=Page[BookRead], status_code=status.HTTP_200_OK, summary="Получить список книг", description="Фильтрация по тексту, жанру и доступности; пагинация и сортировка.")
def list_books(
    pagination: Annotated[PaginationParams, Depends()],
    repo: Annotated[BookRepository, Depends(get_book_repository)],
    q: str | None = Query(default=None, min_length=1, description="Поиск по названию и ISBN"),
    genre: str | None = Query(default=None, min_length=1),
    available_only: bool = False,
    sort: BookSort = "title",
) -> Page[BookRead]:
    items = repo.list()
    if q:
        needle = q.casefold()
        items = [item for item in items if needle in item["title"].casefold() or needle in item["isbn"].casefold()]
    if genre:
        items = [item for item in items if item["genre"].casefold() == genre.casefold()]
    if available_only:
        items = [item for item in items if item["available"]]
    items.sort(key=lambda item: item[sort].casefold() if isinstance(item[sort], str) else item[sort])
    return paginate(items, pagination)


@router.get("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK, summary="Получить книгу по ID", responses={404: {"description": "Книга не найдена"}})
def get_book(
    book_id: int,
    repo: Annotated[BookRepository, Depends(get_book_repository)],
) -> dict:
    try:
        return repo.get(book_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED, summary="Создать книгу", responses={404: {"description": "Автор не найден"}, 409: {"description": "ISBN уже используется"}, 422: {"description": "Ошибка валидации"}})
def create_book(
    data: BookCreate,
    repo: Annotated[BookRepository, Depends(get_book_repository)],
) -> dict:
    try:
        return repo.create(data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.patch("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK, summary="Частично обновить книгу", responses={404: {"description": "Книга или автор не найдены"}, 409: {"description": "ISBN уже используется"}, 422: {"description": "Ошибка валидации"}})
def update_book(
    book_id: int,
    data: BookUpdate,
    repo: Annotated[BookRepository, Depends(get_book_repository)],
) -> dict:
    changes = data.model_dump(exclude_unset=True)
    if not changes or any(value is None for value in changes.values()):
        raise HTTPException(status_code=422, detail="Передайте непустые значения для обновления")
    try:
        return repo.update(book_id, changes)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.delete("/{book_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT, summary="Удалить книгу", responses={404: {"description": "Книга не найдена"}})
def delete_book(
    book_id: int,
    repo: Annotated[BookRepository, Depends(get_book_repository)],
) -> Response:
    try:
        repo.delete(book_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
