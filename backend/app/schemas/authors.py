from pydantic import BaseModel, Field, field_validator


class AuthorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100, examples=["Александр Пушкин"])

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Имя автора не может быть пустым")
        return value


class AuthorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = " ".join(value.split())
        if not value:
            raise ValueError("Имя автора не может быть пустым")
        return value


class AuthorRead(BaseModel):
    id: int
    name: str
