from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_loan_service
from app.schemas.loans import LoanCreate, LoanRead
from app.services.loans import LoanService

router = APIRouter(prefix="/loans", tags=["Loans"])


@router.post("", response_model=LoanRead, status_code=status.HTTP_201_CREATED, summary="Выдать книгу читателю", description="Выполняется одной транзакцией: блокировка книги, проверка свободных экземпляров, запись выдачи.", responses={404: {"description": "Книга или читатель не найдены"}, 409: {"description": "Нет свободных экземпляров, книга снята с выдачи или уже у этого читателя"}, 422: {"description": "Ошибка валидации"}})
def issue_loan(data: LoanCreate, service: Annotated[LoanService, Depends(get_loan_service)]) -> LoanRead:
    return service.issue(data)
