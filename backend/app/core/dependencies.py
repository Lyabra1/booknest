from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository

author_repository = AuthorRepository()
book_repository = BookRepository(author_repository)


def get_author_repository() -> AuthorRepository:
    return author_repository


def get_book_repository() -> BookRepository:
    return book_repository
