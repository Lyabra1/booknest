import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator

ISBN_PATTERN = re.compile(r"^(?:\d{9}[\dX]|\d{13})$")


def normalize_isbn(value: str) -> str:
    """ISBN хранится без дефисов и пробелов: так одну и ту же книгу не записать дважды в разном написании."""
    cleaned = value.replace("-", "").replace(" ", "").upper()
    if not ISBN_PATTERN.fullmatch(cleaned):
        raise ValueError("ISBN: 10 или 13 цифр (дефисы допускаются, у ISBN-10 последним может быть X)")
    return cleaned


class BookFields(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Евгений Онегин"])
    author_id: int = Field(gt=0)
    year: int = Field(ge=1450, le=2100, examples=[1833])
    isbn: str = Field(min_length=10, max_length=17, examples=["978-0-306-40615-7"])
    genre: str = Field(min_length=2, max_length=60, examples=["Роман"])
    available: bool = True  # False означает «снята с выдачи»; свободные экземпляры считаются по выдачам
    copies_total: int = Field(default=1, ge=1, le=1000, description="Сколько экземпляров в библиотеке")

    @field_validator("isbn")
    @classmethod
    def clean_isbn(cls, value: str) -> str:
        return normalize_isbn(value)

    @field_validator("title", "genre")
    @classmethod
    def clean_text(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value


class BookCreate(BookFields):
    pass


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author_id: int | None = Field(default=None, gt=0)
    year: int | None = Field(default=None, ge=1450, le=2100)
    isbn: str | None = Field(default=None, min_length=10, max_length=17)
    genre: str | None = Field(default=None, min_length=2, max_length=60)
    available: bool | None = None
    copies_total: int | None = Field(default=None, ge=1, le=1000)

    @field_validator("isbn")
    @classmethod
    def clean_optional_isbn(cls, value: str | None) -> str | None:
        return None if value is None else normalize_isbn(value)

    @field_validator("title", "genre")
    @classmethod
    def clean_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = " ".join(value.split())
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value


class BookRead(BaseModel):
    id: int
    title: str
    author_id: int
    year: int
    isbn: str
    genre: str
    available: bool
    copies_total: int


BookSort = Literal["title", "year", "genre"]
