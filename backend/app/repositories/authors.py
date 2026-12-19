from app.core.exceptions import ConflictError, NotFoundError
from app.schemas.authors import AuthorCreate, AuthorUpdate


class AuthorRepository:
    def __init__(self):
        self._authors: dict[int, dict] = {}
        self._next_id = 1

    def get_all(self) -> list[dict]:
        return list(self._authors.values())

    def get_by_id(self, author_id: int) -> dict:
        author = self._authors.get(author_id)
        if author is None:
            raise NotFoundError("Автор не найден")
        return author

    def create(self, data: AuthorCreate) -> dict:
        name = data.name.strip()

        if any(author["name"].casefold() == name.casefold()
               for author in self._authors.values()):
            raise ConflictError("Автор с таким именем уже существует")

        author = {"id": self._next_id, "name": name}
        self._authors[self._next_id] = author
        self._next_id += 1
        return author

    def update(self, author_id: int, data: AuthorUpdate) -> dict:
        author = self.get_by_id(author_id)
        name = data.name.strip()

        if any(
            item["id"] != author_id
            and item["name"].casefold() == name.casefold()
            for item in self._authors.values()
        ):
            raise ConflictError("Автор с таким именем уже существует")

        author["name"] = name
        return author

    def delete(self, author_id: int) -> None:
        self.get_by_id(author_id)
        del self._authors[author_id]