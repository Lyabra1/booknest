from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel

T = TypeVar("T")


class PaginationParams:
    def __init__(
        self,
        page: int = Query(default=1, ge=1, description="Номер страницы, начиная с 1"),
        size: int = Query(default=10, ge=1, le=100, description="Размер страницы (1–100)"),
    ) -> None:
        self.page = page
        self.size = size


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int


def paginate(items: list[T], params: PaginationParams) -> Page[T]:
    start = (params.page - 1) * params.size
    return Page[T](
        items=items[start : start + params.size],
        total=len(items),
        page=params.page,
        size=params.size,
    )
