-- BookNest, лабораторная 8A: два индекса и планы EXPLAIN ANALYZE до и после.
-- Запуск: psql -d booknest -f db/explain.sql
-- Весь скрипт выполняется внутри транзакции и заканчивается ROLLBACK: тестовые 200 000 выдач и индексы
-- в базе не остаются. Сравнивайте строки Execution Time и тип узла (Seq Scan / Index Scan).

BEGIN;

-- На 20 выдачах планировщик всегда выберет Seq Scan, поэтому временно добавляем много данных.
-- Номера пользователей берём из самой вставки: счётчик id не откатывается, поэтому числа заранее знать нельзя.
CREATE TEMP TABLE bulk_users (rn serial, id integer) ON COMMIT DROP;

WITH new_users AS (
    INSERT INTO users (email, password_hash)
    SELECT 'bulk' || n || '@booknest.kz', 'x' FROM generate_series(1, 2000) AS n
    RETURNING id
)
INSERT INTO bulk_users (id) SELECT id FROM new_users;

INSERT INTO loans (book_id, user_id, issued_at, due_at, returned_at)
SELECT 1 + (n % 30),
       u.id,
       CURRENT_DATE - 400 + (n % 390),
       CURRENT_DATE - 400 + (n % 390) + 14,
       CASE WHEN n % 100 = 0 THEN NULL ELSE CURRENT_DATE - 400 + (n % 390) + 7 END
FROM generate_series(1, 200000) AS n
JOIN bulk_users u ON u.rn = 1 + (n % 2000)
ON CONFLICT DO NOTHING;

ANALYZE loans;

\echo === Запрос A: история выдач читателя (профиль)
\echo === ДО индекса
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM loans WHERE user_id = (SELECT id FROM bulk_users WHERE rn = 1500) ORDER BY issued_at DESC;

\echo === Запрос B: когда книгу брали в последний раз
\echo === ДО индекса
EXPLAIN (ANALYZE, BUFFERS)
SELECT max(issued_at) FROM loans WHERE book_id = 7;

-- Индекс 1: поиск по читателю и сортировка по дате в одном индексе.
CREATE INDEX idx_loans_user_issued ON loans (user_id, issued_at DESC);
-- Индекс 2: по книге и дате выдачи. Для max(issued_at) достаточно взять последнюю запись индекса.
CREATE INDEX idx_loans_book_issued ON loans (book_id, issued_at);

ANALYZE loans;

\echo === Запрос A ПОСЛЕ индекса idx_loans_user_issued
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM loans WHERE user_id = (SELECT id FROM bulk_users WHERE rn = 1500) ORDER BY issued_at DESC;

\echo === Запрос B ПОСЛЕ индекса idx_loans_book_issued
EXPLAIN (ANALYZE, BUFFERS)
SELECT max(issued_at) FROM loans WHERE book_id = 7;

ROLLBACK;
