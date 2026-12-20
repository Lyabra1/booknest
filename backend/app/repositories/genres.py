from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Genre


class GenreRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_or_create(self, name: str) -> Genre:
        genre = self._db.scalar(select(Genre).where(func.lower(Genre.name) == name.lower()))
        if genre is None:
            genre = Genre(name=name)
            self._db.add(genre)
            self._db.flush()
        return genre
