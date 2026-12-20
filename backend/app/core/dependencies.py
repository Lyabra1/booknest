from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.repositories.genres import GenreRepository
from app.repositories.loans import LoanRepository
from app.repositories.users import UserRepository
from app.services.authors import AuthorService
from app.services.books import BookService
from app.services.loans import LoanService

DbSession = Annotated[Session, Depends(get_db)]


def get_book_service(db: DbSession) -> BookService:
    return BookService(db, BookRepository(db), AuthorRepository(db), GenreRepository(db))


def get_author_service(db: DbSession) -> AuthorService:
    return AuthorService(db, AuthorRepository(db), BookRepository(db))


def get_loan_service(db: DbSession) -> LoanService:
    return LoanService(db, LoanRepository(db), BookRepository(db), UserRepository(db))
