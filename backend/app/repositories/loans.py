from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Loan


class LoanRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def count_active(self, book_id: int) -> int:
        query = select(func.count(Loan.id)).where(Loan.book_id == book_id, Loan.returned_at.is_(None))
        return self._db.scalar(query) or 0

    def has_active(self, book_id: int, user_id: int) -> bool:
        query = select(Loan.id).where(Loan.book_id == book_id, Loan.user_id == user_id, Loan.returned_at.is_(None))
        return self._db.scalar(query.limit(1)) is not None

    def add(self, loan: Loan) -> Loan:
        self._db.add(loan)
        self._db.flush()
        return loan
