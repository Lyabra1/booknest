from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError


@contextmanager
def committed(db: Session, conflict_message: str) -> Iterator[None]:
    """Выполняет изменения и фиксирует транзакцию. Нарушение ограничения базы (уникальность, внешний ключ)
    превращается в ConflictError (HTTP 409), а транзакция откатывается. Это страховка к проверкам в сервисе:
    она ловит и гонки двух одновременных запросов."""
    try:
        yield
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(conflict_message) from exc
