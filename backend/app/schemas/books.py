from typing import Literal

from pydantic import BaseModel, Field, field_validator


class BookFields(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Евгений Онегин"])
    author_id: int = Field(gt=0)
    year: int = Field(ge=1450, le=2100, examples=[1833])
    isbn: str = Field(min_length=10, max_length=17, examples=["978-0-306-40615-7"])
    genre: str = Field(min_length=2, max_length=60, examples=["Роман"])
    available: bool = True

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


BookSort = Literal["title", "year", "genre"]
