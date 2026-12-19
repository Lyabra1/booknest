from pydantic import BaseModel, ConfigDict, Field, field_validator


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author_id: int = Field(gt=0)
    year: int | None = Field(default=None, ge=0, le=2100)
    rating: float | None = Field(default=None, ge=0, le=5)
    cover_id: int | None = Field(default=None, gt=0)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Название книги не может быть пустым")
        return value


class BookUpdate(BookCreate):
    pass


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author_id: int
    year: int | None
    rating: float | None
    cover_id: int | None