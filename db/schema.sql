-- BookNest, лабораторная 8A: схема PostgreSQL (3НФ).
-- Запуск: psql -d booknest -f db/schema.sql
-- Скрипт можно запускать повторно: сначала удаляет таблицы.

DROP TABLE IF EXISTS loans, profiles, users, book_genres, books, genres, authors CASCADE;

CREATE TABLE authors (
    id    integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name  varchar(100) NOT NULL,
    CONSTRAINT uq_authors_name UNIQUE (name),
    CONSTRAINT ck_authors_name_len CHECK (char_length(btrim(name)) >= 2)
);

CREATE TABLE genres (
    id    integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name  varchar(60) NOT NULL,
    CONSTRAINT uq_genres_name UNIQUE (name)
);

-- Книга: у одной книги один автор (1:N). Доступность не хранится: она считается как
-- copies_total минус число невозвращённых выдач, иначе данные дублировались бы с таблицей loans.
CREATE TABLE books (
    id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title        varchar(200) NOT NULL,
    author_id    integer NOT NULL,
    year         smallint NOT NULL,
    isbn         varchar(17) NOT NULL,
    copies_total integer NOT NULL DEFAULT 1,
    CONSTRAINT fk_books_author FOREIGN KEY (author_id) REFERENCES authors (id) ON DELETE RESTRICT,
    CONSTRAINT uq_books_isbn UNIQUE (isbn),
    CONSTRAINT ck_books_title_len CHECK (char_length(btrim(title)) >= 1),
    CONSTRAINT ck_books_year CHECK (year BETWEEN 1450 AND 2100),
    CONSTRAINT ck_books_isbn_format CHECK (isbn ~ '^([0-9]{9}[0-9X]|[0-9]{13})$'),
    CONSTRAINT ck_books_copies CHECK (copies_total >= 1)
);

-- Связь многие-ко-многим: у книги несколько жанров, у жанра много книг. Ключ составной.
CREATE TABLE book_genres (
    book_id   integer NOT NULL,
    genre_id  integer NOT NULL,
    PRIMARY KEY (book_id, genre_id),
    CONSTRAINT fk_bg_book  FOREIGN KEY (book_id)  REFERENCES books (id)  ON DELETE CASCADE,
    CONSTRAINT fk_bg_genre FOREIGN KEY (genre_id) REFERENCES genres (id) ON DELETE RESTRICT
);

CREATE TABLE users (
    id             integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email          varchar(120) NOT NULL,
    password_hash  varchar(255) NOT NULL,
    role           varchar(20) NOT NULL DEFAULT 'reader',
    created_at     timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT ck_users_email_format CHECK (email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
    CONSTRAINT ck_users_role CHECK (role IN ('reader', 'librarian', 'admin'))
);

-- Связь один-к-одному: ключ профиля одновременно внешний ключ на пользователя.
CREATE TABLE profiles (
    user_id     integer PRIMARY KEY,
    full_name   varchar(100) NOT NULL,
    phone       varchar(20),
    birth_date  date,
    CONSTRAINT fk_profiles_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT uq_profiles_phone UNIQUE (phone),
    CONSTRAINT ck_profiles_name_len CHECK (char_length(btrim(full_name)) >= 2),
    CONSTRAINT ck_profiles_birth CHECK (birth_date IS NULL OR birth_date <= CURRENT_DATE)
);

-- Выдача книги читателю. returned_at пусто, пока книга на руках.
CREATE TABLE loans (
    id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    book_id      integer NOT NULL,
    user_id      integer NOT NULL,
    issued_at    date NOT NULL DEFAULT CURRENT_DATE,
    due_at       date NOT NULL,
    returned_at  date,
    note         varchar(300),
    CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE RESTRICT,
    CONSTRAINT fk_loans_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT,
    CONSTRAINT ck_loans_due CHECK (due_at > issued_at),
    CONSTRAINT ck_loans_returned CHECK (returned_at IS NULL OR returned_at >= issued_at)
);

-- Один читатель не может одновременно держать две выдачи одной и той же книги.
CREATE UNIQUE INDEX uq_loans_active ON loans (book_id, user_id) WHERE returned_at IS NULL;
