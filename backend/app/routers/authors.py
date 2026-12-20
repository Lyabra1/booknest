from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.core.dependencies import get_author_service, get_book_service
from app.core.pagination import Page, PaginationParams
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.books import BookRead
from app.services.authors import AuthorService
from app.services.books import BookService

router = APIRouter(prefix="/authors", tags=["Authors"])
Service = Annotated[AuthorService, Depends(get_author_service)]


@router.get("", response_model=Page[AuthorRead], status_code=status.HTTP_200_OK, summary="Получить список авторов")
def list_authors(pagination: Annotated[PaginationParams, Depends()], service: Service) -> Page[AuthorRead]:
    return service.list(pagination)


@router.get("/{author_id}", response_model=AuthorRead, status_code=status.HTTP_200_OK, summary="Получить автора по ID", responses={404: {"description": "Автор не найден"}})
def get_author(author_id: int, service: Service) -> AuthorRead:
    return service.get(author_id)


@router.post("", response_model=AuthorRead, status_code=status.HTTP_201_CREATED, summary="Создать автора", responses={409: {"description": "Автор с таким именем уже существует"}, 422: {"description": "Ошибка валидации"}})
def create_author(data: AuthorCreate, service: Service) -> AuthorRead:
    return service.create(data)


@router.patch("/{author_id}", response_model=AuthorRead, status_code=status.HTTP_200_OK, summary="Частично обновить автора", responses={404: {"description": "Автор не найден"}, 409: {"description": "Автор с таким именем уже существует"}, 422: {"description": "Ошибка валидации"}})
def update_author(author_id: int, data: AuthorUpdate, service: Service) -> AuthorRead:
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Не передано ни одного поля для обновления")
    if changes.get("name") is None:
        raise HTTPException(status_code=422, detail="Имя автора не может быть null")
    return service.update(author_id, changes)


@router.delete("/{author_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT, summary="Удалить автора", responses={404: {"description": "Автор не найден"}, 409: {"description": "У книг автора есть история выдач"}})
def delete_author(author_id: int, service: Service) -> Response:
    service.delete(author_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{author_id}/books", response_model=Page[BookRead], status_code=status.HTTP_200_OK, summary="Получить книги автора", responses={404: {"description": "Автор не найден"}})
def list_author_books(
    author_id: int,
    pagination: Annotated[PaginationParams, Depends()],
    service: Annotated[BookService, Depends(get_book_service)],
) -> Page[BookRead]:
    return service.list_by_author(author_id, pagination)
