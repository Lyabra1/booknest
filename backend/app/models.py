"""Модели SQLAlchemy. Соответствуют схеме из db/schema.sql (лабораторная 8A)."""

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    SmallInteger,
    String,
    Table,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"
    __table_args__ = (
        UniqueConstraint("name", name="uq_authors_name"),
        CheckConstraint("char_length(btrim(name)) >= 2", name="ck_authors_name_len"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    books: Mapped[list["Book"]] = relationship(back_populates="author", passive_deletes=True)


class Genre(Base):
    __tablename__ = "genres"
    __table_args__ = (UniqueConstraint("name", name="uq_genres_name"),)

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(60))


# Таблица-связка M:N с составным ключом.
book_genres = Table(
    "book_genres",
    Base.metadata,
    Column("book_id", Integer, ForeignKey("books.id", name="fk_bg_book", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", Integer, ForeignKey("genres.id", name="fk_bg_genre", ondelete="RESTRICT"), primary_key=True),
)


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        UniqueConstraint("isbn", name="uq_books_isbn"),
        CheckConstraint("char_length(btrim(title)) >= 1", name="ck_books_title_len"),
        CheckConstraint("year BETWEEN 1450 AND 2100", name="ck_books_year"),
        CheckConstraint("isbn ~ '^([0-9]{9}[0-9X]|[0-9]{13})$'", name="ck_books_isbn_format"),
        CheckConstraint("copies_total >= 1", name="ck_books_copies"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", name="fk_books_author", ondelete="RESTRICT"))
    year: Mapped[int] = mapped_column(SmallInteger)
    isbn: Mapped[str] = mapped_column(String(17))
    copies_total: Mapped[int] = mapped_column(Integer, server_default="1")
    # Книга снята с выдачи (списана). Это отдельный признак, а не производное значение, поэтому он хранится.
    is_withdrawn: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))

    author: Mapped[Author] = relationship(back_populates="books")
    genres: Mapped[list[Genre]] = relationship(secondary=book_genres, order_by=Genre.name, passive_deletes=True)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint(r"email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'", name="ck_users_email_format"),
        CheckConstraint("role IN ('reader', 'librarian', 'admin')", name="ck_users_role"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    email: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), server_default="reader")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    profile: Mapped["Profile | None"] = relationship(back_populates="user", uselist=False, passive_deletes=True)


class Profile(Base):
    __tablename__ = "profiles"
    __table_args__ = (
        UniqueConstraint("phone", name="uq_profiles_phone"),
        CheckConstraint("char_length(btrim(full_name)) >= 2", name="ck_profiles_name_len"),
        CheckConstraint("birth_date IS NULL OR birth_date <= CURRENT_DATE", name="ck_profiles_birth"),
    )

    # Связь 1:1: первичный ключ профиля одновременно внешний ключ на пользователя.
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", name="fk_profiles_user", ondelete="CASCADE"), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20))
    birth_date: Mapped[date | None] = mapped_column(Date)

    user: Mapped[User] = relationship(back_populates="profile")


class Loan(Base):
    __tablename__ = "loans"
    __table_args__ = (
        CheckConstraint("due_at > issued_at", name="ck_loans_due"),
        CheckConstraint("returned_at IS NULL OR returned_at >= issued_at", name="ck_loans_returned"),
        # Читатель не может держать две выдачи одной книги одновременно.
        Index("uq_loans_active", "book_id", "user_id", unique=True, postgresql_where=text("returned_at IS NULL")),
        Index("idx_loans_user_issued", "user_id", text("issued_at DESC")),
        Index("idx_loans_book_issued", "book_id", "issued_at"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", name="fk_loans_book", ondelete="RESTRICT"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", name="fk_loans_user", ondelete="RESTRICT"))
    issued_at: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    due_at: Mapped[date] = mapped_column(Date)
    returned_at: Mapped[date | None] = mapped_column(Date)
    note: Mapped[str | None] = mapped_column(String(300))
