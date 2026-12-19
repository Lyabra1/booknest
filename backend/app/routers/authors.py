from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.core.dependencies import get_author_repository, get_book_repository
from app.core.exceptions import NotFoundError
from app.core.pagination import Page, PaginationParams, paginate
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.books import BookRead

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("", response_model=Page[AuthorRead], status_code=status.HTTP_200_OK, summary="Получить список авторов")
def list_authors(
    pagination: Annotated[PaginationParams, Depends()],
    repo: Annotated[AuthorRepository, Depends(get_author_repository)],
) -> Page[AuthorRead]:
    return paginate(repo.list(), pagination)


@router.get("/{author_id}", response_model=AuthorRead, status_code=status.HTTP_200_OK, summary="Получить автора по ID", responses={404: {"description": "Автор не найден"}})
def get_author(
    author_id: int,
    repo: Annotated[AuthorRepository, Depends(get_author_repository)],
) -> dict:
    try:
        return repo.get(author_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("", response_model=AuthorRead, status_code=status.HTTP_201_CREATED, summary="Создать автора", responses={422: {"description": "Ошибка валидации"}})
def create_author(
    data: AuthorCreate,
    repo: Annotated[AuthorRepository, Depends(get_author_repository)],
) -> dict:
    return repo.create(data)


@router.patch("/{author_id}", response_model=AuthorRead, status_code=status.HTTP_200_OK, summary="Частично обновить автора", responses={404: {"description": "Автор не найден"}, 422: {"description": "Ошибка валидации"}})
def update_author(
    author_id: int,
    data: AuthorUpdate,
    repo: Annotated[AuthorRepository, Depends(get_author_repository)],
) -> dict:
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Не передано ни одного поля для обновления")
    if changes.get("name") is None:
        raise HTTPException(status_code=422, detail="Имя автора не может быть null")
    try:
        return repo.update(author_id, changes)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/{author_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT, summary="Удалить автора", responses={404: {"description": "Автор не найден"}})
def delete_author(
    author_id: int,
    repo: Annotated[AuthorRepository, Depends(get_author_repository)],
) -> Response:
    try:
        repo.delete(author_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{author_id}/books", response_model=Page[BookRead], status_code=status.HTTP_200_OK, summary="Получить книги автора", responses={404: {"description": "Автор не найден"}})
def list_author_books(
    author_id: int,
    pagination: Annotated[PaginationParams, Depends()],
    repo: Annotated[BookRepository, Depends(get_book_repository)],
) -> Page[BookRead]:
    try:
        return paginate(repo.by_author(author_id), pagination)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
