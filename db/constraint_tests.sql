-- BookNest, лабораторная 8A: три заведомо некорректные вставки и одно удаление.
-- Каждая команда должна завершиться ошибкой: текст ошибки покажет, какое ограничение сработало.
-- Запуск: psql -d booknest -f db/constraint_tests.sql   (без ON_ERROR_STOP, чтобы дошло до конца)

-- 1. Повторный ISBN: нарушение уникальности uq_books_isbn
INSERT INTO books (title, author_id, year, isbn, copies_total)
VALUES ('Дубликат', 1, 2000, (SELECT isbn FROM books WHERE id = 1), 1);

-- 2. Книга несуществующего автора: нарушение внешнего ключа fk_books_author
INSERT INTO books (title, author_id, year, isbn, copies_total)
VALUES ('Книга без автора', 999, 2000, '9780000000002', 1);

-- 3. Выдача со сроком возврата раньше даты выдачи: нарушение CHECK ck_loans_due
INSERT INTO loans (book_id, user_id, issued_at, due_at)
VALUES (1, 1, CURRENT_DATE, CURRENT_DATE - 1);

-- 4. Удаление автора, у которого есть книги: срабатывает ON DELETE RESTRICT
DELETE FROM authors WHERE id = 1;
