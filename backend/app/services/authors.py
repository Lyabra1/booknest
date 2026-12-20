from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import Page, PaginationParams, make_page
from app.core.transaction import committed
from app.models import Author
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.schemas.authors import AuthorCreate, AuthorRead

DUPLICATE_NAME = "Автор с таким именем уже существует"


class AuthorService:
    def __init__(self, db: Session, authors: AuthorRepository, books: BookRepository) -> None:
        self._db = db
        self._authors = authors
        self._books = books

    def _get(self, author_id: int) -> Author:
        author = self._authors.get(author_id)
        if author is None:
            raise NotFoundError("Автор не найден")
        return author

    def list(self, pagination: PaginationParams) -> Page[AuthorRead]:
        items, total = self._authors.list_page(pagination.offset, pagination.size)
        return make_page([AuthorRead(id=a.id, name=a.name) for a in items], total, pagination)

    def get(self, author_id: int) -> AuthorRead:
        author = self._get(author_id)
        return AuthorRead(id=author.id, name=author.name)

    def create(self, data: AuthorCreate) -> AuthorRead:
        with committed(self._db, DUPLICATE_NAME):
            author = self._authors.add(Author(name=data.name))
        return AuthorRead(id=author.id, name=author.name)

    def update(self, author_id: int, changes: dict) -> AuthorRead:
        author = self._get(author_id)
        with committed(self._db, DUPLICATE_NAME):
            author.name = changes["name"]
        return AuthorRead(id=author.id, name=author.name)

    def delete(self, author_id: int) -> None:
        author = self._get(author_id)
        # Правило сервиса: книги автора удаляются вместе с ним, но только если по ним не было выдач.
        # База страхует от случайного каскада: внешний ключ books.author_id имеет ON DELETE RESTRICT.
        if self._authors.has_loans(author_id):
            raise ConflictError("У книг автора есть история выдач, удалить автора нельзя")
        with committed(self._db, "Автора нельзя удалить: на него ссылаются другие записи"):
            self._books.delete_by_author(author_id)
            self._authors.delete(author)
