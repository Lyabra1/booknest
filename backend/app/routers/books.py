from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.dependencies import get_book_service
from app.core.pagination import Page, PaginationParams
from app.schemas.books import BookCreate, BookRead, BookSort, BookUpdate
from app.services.books import BookService

router = APIRouter(prefix="/books", tags=["Books"])
Service = Annotated[BookService, Depends(get_book_service)]


@router.get("", response_model=Page[BookRead], status_code=status.HTTP_200_OK, summary="Получить список книг", description="Фильтрация по тексту, жанру и доступности; пагинация и сортировка выполняются в базе данных.")
def list_books(
    pagination: Annotated[PaginationParams, Depends()],
    service: Service,
    q: str | None = Query(default=None, min_length=1, description="Поиск по названию и ISBN"),
    genre: str | None = Query(default=None, min_length=1),
    available_only: bool = False,
    sort: BookSort = "title",
) -> Page[BookRead]:
    return service.list(pagination, q, genre, available_only, sort)


@router.get("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK, summary="Получить книгу по ID", responses={404: {"description": "Книга не найдена"}})
def get_book(book_id: int, service: Service) -> BookRead:
    return service.get(book_id)


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED, summary="Создать книгу", responses={404: {"description": "Автор не найден"}, 409: {"description": "ISBN уже используется"}, 422: {"description": "Ошибка валидации"}})
def create_book(data: BookCreate, service: Service) -> BookRead:
    return service.create(data)


@router.patch("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK, summary="Частично обновить книгу", responses={404: {"description": "Книга или автор не найдены"}, 409: {"description": "ISBN уже используется"}, 422: {"description": "Ошибка валидации"}})
def update_book(book_id: int, data: BookUpdate, service: Service) -> BookRead:
    changes = data.model_dump(exclude_unset=True)
    if not changes or any(value is None for value in changes.values()):
        raise HTTPException(status_code=422, detail="Передайте непустые значения для обновления")
    return service.update(book_id, changes)


@router.delete("/{book_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT, summary="Удалить книгу", responses={404: {"description": "Книга не найдена"}, 409: {"description": "У книги есть история выдач"}})
def delete_book(book_id: int, service: Service) -> Response:
    service.delete(book_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
