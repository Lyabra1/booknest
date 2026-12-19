from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.core.dependencies import (
    get_author_repository,
    get_book_repository,
)
from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("/", response_model=list[AuthorRead])
def get_authors(
    repository: AuthorRepository = Depends(get_author_repository),
):
    return repository.get_all()


@router.get("/{author_id}", response_model=AuthorRead)
def get_author(
    author_id: int,
    repository: AuthorRepository = Depends(get_author_repository),
):
    try:
        return repository.get_by_id(author_id)
    except NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.post(
    "/",
    response_model=AuthorRead,
    status_code=status.HTTP_201_CREATED,
)
def create_author(
    data: AuthorCreate,
    repository: AuthorRepository = Depends(get_author_repository),
):
    try:
        return repository.create(data)
    except ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.put("/{author_id}", response_model=AuthorRead)
def update_author(
    author_id: int,
    data: AuthorUpdate,
    repository: AuthorRepository = Depends(get_author_repository),
):
    try:
        return repository.update(author_id, data)
    except NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(
    author_id: int,
    authors: AuthorRepository = Depends(get_author_repository),
    books: BookRepository = Depends(get_book_repository),
):
    try:
        authors.get_by_id(author_id)

        if books.has_author(author_id):
            raise HTTPException(
                status_code=409,
                detail="Нельзя удалить автора, у которого есть книги",
            )

        authors.delete(author_id)
    except NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    return Response(status_code=status.HTTP_204_NO_CONTENT)