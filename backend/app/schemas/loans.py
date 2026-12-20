from datetime import date, timedelta

from pydantic import BaseModel, Field, field_validator

DEFAULT_LOAN_DAYS = 14


class LoanCreate(BaseModel):
    book_id: int = Field(gt=0)
    user_id: int = Field(gt=0)
    due_at: date | None = Field(default=None, description="Срок возврата; по умолчанию через 14 дней")
    note: str | None = Field(default=None, max_length=300)

    @field_validator("due_at")
    @classmethod
    def due_in_future(cls, value: date | None) -> date | None:
        if value is not None and value <= date.today():
            raise ValueError("Срок возврата должен быть позже сегодняшнего дня")
        return value

    def resolved_due_at(self) -> date:
        return self.due_at or date.today() + timedelta(days=DEFAULT_LOAN_DAYS)


class LoanRead(BaseModel):
    id: int
    book_id: int
    user_id: int
    issued_at: date
    due_at: date
    returned_at: date | None
    note: str | None
