from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models import Loan
from app.repositories.books import BookRepository
from app.repositories.loans import LoanRepository
from app.repositories.users import UserRepository
from app.schemas.loans import LoanCreate, LoanRead


class LoanService:
    def __init__(self, db: Session, loans: LoanRepository, books: BookRepository, users: UserRepository) -> None:
        self._db = db
        self._loans = loans
        self._books = books
        self._users = users

    def issue(self, data: LoanCreate) -> LoanRead:
        """Выдача книги одной транзакцией: блокировка книги, проверка свободных экземпляров, запись выдачи."""
        try:
            # Блокируем строку книги. Два читателя, которые одновременно берут последний экземпляр,
            # выполняются по очереди: второй увидит уже созданную выдачу и получит 409.
            book = self._books.get_for_update(data.book_id)
            if book is None:
                raise NotFoundError("Книга не найдена")
            if self._users.get(data.user_id) is None:
                raise NotFoundError("Читатель не найден")
            if book.is_withdrawn:
                raise ConflictError("Книга снята с выдачи")
            if self._loans.has_active(book.id, data.user_id):
                raise ConflictError("Читатель уже держит эту книгу")
            if self._loans.count_active(book.id) >= book.copies_total:
                raise ConflictError("Все экземпляры книги уже выданы")
            loan = self._loans.add(
                Loan(
                    book_id=book.id, user_id=data.user_id, issued_at=date.today(),
                    due_at=data.resolved_due_at(), note=data.note,
                )
            )
            self._db.commit()
        except (NotFoundError, ConflictError):
            self._db.rollback()  # снимаем блокировку сразу, не дожидаясь закрытия сессии
            raise
        except IntegrityError as exc:
            self._db.rollback()
            raise ConflictError("Выдача нарушает ограничения базы данных") from exc
        return LoanRead(
            id=loan.id, book_id=loan.book_id, user_id=loan.user_id, issued_at=loan.issued_at,
            due_at=loan.due_at, returned_at=loan.returned_at, note=loan.note,
        )
