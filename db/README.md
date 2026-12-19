# База данных BookNest (лабораторная 8, часть A)

PostgreSQL, схема в третьей нормальной форме. Здесь только SQL, без ORM (SQLAlchemy и Alembic будут в части B).

## ER-диаграмма

```mermaid
erDiagram
    authors ||--o{ books : "пишет (1:N)"
    books ||--o{ book_genres : "имеет"
    genres ||--o{ book_genres : "описывает"
    users ||--|| profiles : "имеет (1:1)"
    users ||--o{ loans : "берёт"
    books ||--o{ loans : "выдаётся"

    authors { int id PK
              string name UK }
    genres { int id PK
             string name UK }
    books { int id PK
            string title
            int author_id FK
            int year
            string isbn UK
            int copies_total }
    book_genres { int book_id PK,FK
                  int genre_id PK,FK }
    users { int id PK
            string email UK
            string password_hash
            string role
            timestamptz created_at }
    profiles { int user_id PK,FK
               string full_name
               string phone UK
               date birth_date }
    loans { int id PK
            int book_id FK
            int user_id FK
            date issued_at
            date due_at
            date returned_at
            string note }
```

## Таблицы

| Таблица | Что хранит | Связь |
| --- | --- | --- |
| authors | авторы | 1:N с books |
| genres | жанры | M:N с books через book_genres |
| books | книги, число экземпляров `copies_total` | N:1 к authors |
| book_genres | таблица-связка, составной ключ (book_id, genre_id) | M:N |
| users | учётные записи: e-mail, хеш пароля, роль | 1:1 с profiles |
| profiles | ФИО, телефон, дата рождения; ключ `user_id` совпадает с внешним ключом | 1:1 |
| loans | выдачи; `returned_at` пусто, пока книга на руках | N:1 к books и users |

Доступность книги нигде не хранится: она вычисляется как `copies_total` минус число выдач с пустым `returned_at`. Если хранить ещё и счётчик свободных экземпляров, он дублировал бы таблицу loans и мог бы разойтись с ней. Из-за этого нет полей со списками значений и дублирования данных.

## Ограничения целостности (больше десяти)

| Таблица | Ограничение |
| --- | --- |
| authors | `uq_authors_name` (уникальное имя), `ck_authors_name_len` (не короче 2 символов) |
| genres | `uq_genres_name` |
| books | `uq_books_isbn`, `ck_books_isbn_format` (10 или 13 цифр), `ck_books_year` (1450–2100), `ck_books_copies` (не меньше 1), `ck_books_title_len` |
| users | `uq_users_email`, `ck_users_email_format`, `ck_users_role` (reader, librarian, admin) |
| profiles | `uq_profiles_phone`, `ck_profiles_name_len`, `ck_profiles_birth` (не в будущем) |
| loans | `ck_loans_due` (срок позже даты выдачи), `ck_loans_returned` (возврат не раньше выдачи), `uq_loans_active` (читатель не держит две выдачи одной книги) |

## Выбор ON DELETE

| Внешний ключ | Поведение | Почему |
| --- | --- | --- |
| books.author_id → authors | RESTRICT | автора с книгами удалять нельзя: каталог не должен молча терять книги |
| book_genres.book_id → books | CASCADE | строка связки без книги бессмысленна, удаляется вместе с ней |
| book_genres.genre_id → genres | RESTRICT | жанр, который ещё используется, удалять нельзя |
| profiles.user_id → users | CASCADE | профиль это часть пользователя, отдельно жить не может |
| loans.book_id → books | RESTRICT | история выдач нужна для отчётов, книгу с выдачами удалять нельзя |
| loans.user_id → users | RESTRICT | то же самое для читателя: историю не теряем |

## Порядок запуска

Нужен установленный PostgreSQL 14 и новее (команда `psql` в PATH). Из корня репозитория:

```
createdb booknest
psql -d booknest -f db/schema.sql
psql -d booknest -f db/seed.sql
psql -d booknest -f db/queries.sql
```

Если `createdb` просит пользователя, добавьте `-U postgres`. С нуля: `dropdb booknest`, затем те же команды. `schema.sql` можно запускать повторно, он сам удаляет таблицы.

Данные: 5 авторов, 5 жанров, 30 книг, 10 пользователей с профилями, 20 выдач (часть возвращена, 9 на руках, из них 3 просрочены). Даты считаются от текущего дня, поэтому просроченные выдачи есть всегда.

## Запросы

`db/queries.sql` содержит 12 запросов: каталог с агрегатами, просроченные выдачи, топ авторов, читатели без выдач, статистика по жанрам, пагинация, доступные книги, средний срок чтения, читатели с несколькими книгами, рейтинг книг (оконная функция), поиск, история читателя.

## Проверка ограничений

`db/constraint_tests.sql` выполняет три некорректные вставки и одно запрещённое удаление. Каждая команда должна упасть с ошибкой:

```
psql -d booknest -f db/constraint_tests.sql > db/results/constraints.txt 2>&1
```

Ожидается: нарушение уникальности `uq_books_isbn`, внешнего ключа `fk_books_author`, проверки `ck_loans_due` и `ON DELETE RESTRICT` у `fk_books_author`.

## Индексы и планы запросов

`db/explain.sql` временно добавляет 200 000 выдач (на 20 строках планировщик всегда выбирает полный перебор), замеряет два запроса, создаёт индексы, замеряет снова и в конце откатывает всё через `ROLLBACK`.

```
psql -d booknest -f db/explain.sql > db/results/explain.txt 2>&1
```

| Индекс | Запрос | Что он даёт |
| --- | --- | --- |
| `idx_loans_user_issued (user_id, issued_at DESC)` | история выдач читателя, новые сверху | вместо перебора всей таблицы (Seq Scan) идёт поиск по индексу (Index Scan), сортировка уже заложена в порядок индекса |
| `idx_loans_book_issued (book_id, issued_at)` | когда книгу брали в последний раз, `max(issued_at)` | достаточно прочитать последнюю запись индекса (Index Only Scan Backward), строки таблицы не читаются |

Результат `Execution Time` до и после смотрите в `db/results/explain.txt`.
