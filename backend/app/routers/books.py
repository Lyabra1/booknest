from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.dependencies import get_book_repository
from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import get_pagination
from app.repositories.books import BookRepository
from app.schemas.books import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=list[BookRead])
def get_books(
    pagination: dict = Depends(get_pagination),
    search: str | None = Query(default=None, min_length=1),
    author_id: int | None = Query(default=None, gt=0),
    year: int | None = Query(default=None, ge=0, le=2100),
    sort_by: str = Query(default="title", pattern="^(title|year|rating)$"),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    repository: BookRepository = Depends(get_book_repository),
):
    books = repository.get_all()

    if search:
        search = search.casefold()
        books = [
            book for book in books
            if search in book["title"].casefold()
        ]

    if author_id is not None:
        books = [
            book for book in books
            if book["author_id"] == author_id
        ]

    if year is not None:
        books = [
            book for book in books
            if book["year"] == year
        ]

    books.sort(
        key=lambda book: (
            book[sort_by] is None,
            book[sort_by] if book[sort_by] is not None else 0
        ),
        reverse=(order == "desc"),
    )

    start = pagination["offset"]
    end = start + pagination["limit"]

    return books[start:end]


@router.get("/{book_id}", response_model=BookRead)
def get_book(
    book_id: int,
    repository: BookRepository = Depends(get_book_repository),
):
    try:
        return repository.get_by_id(book_id)
    except NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.post(
    "/",
    response_model=BookRead,
    status_code=status.HTTP_201_CREATED,
)
def create_book(
    data: BookCreate,
    repository: BookRepository = Depends(get_book_repository),
):
    try:
        return repository.create(data)
    except NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.put("/{book_id}", response_model=BookRead)
def update_book(
    book_id: int,
    data: BookUpdate,
    repository: BookRepository = Depends(get_book_repository),
):
    try:
        return repository.update(book_id, data)
    except NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    repository: BookRepository = Depends(get_book_repository),
):
    try:
        repository.delete(book_id)
    except NotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    return Response(status_code=status.HTTP_204_NO_CONTENT)