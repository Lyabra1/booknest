-- BookNest, лабораторная 8A: 12 SQL-запросов. Запуск: psql -d booknest -f db/queries.sql

-- 1. Каталог с агрегатами: автор, жанры списком, сколько экземпляров на руках и сколько свободно
SELECT b.id, b.title, a.name AS author, b.year,
       string_agg(DISTINCT g.name, ', ' ORDER BY g.name) AS genres,
       b.copies_total,
       count(DISTINCT l.id) AS on_loan,
       b.copies_total - count(DISTINCT l.id) AS free_copies
FROM books b
JOIN authors a ON a.id = b.author_id
LEFT JOIN book_genres bg ON bg.book_id = b.id
LEFT JOIN genres g ON g.id = bg.genre_id
LEFT JOIN loans l ON l.book_id = b.id AND l.returned_at IS NULL
GROUP BY b.id, a.name
ORDER BY b.title;

-- 2. Просроченные выдачи: кто, что и на сколько дней задержал
SELECT p.full_name, b.title, l.due_at, CURRENT_DATE - l.due_at AS days_overdue
FROM loans l
JOIN users u ON u.id = l.user_id
JOIN profiles p ON p.user_id = u.id
JOIN books b ON b.id = l.book_id
WHERE l.returned_at IS NULL AND l.due_at < CURRENT_DATE
ORDER BY days_overdue DESC;

-- 3. Топ авторов по числу выдач
SELECT a.name, count(l.id) AS loans_count
FROM authors a
JOIN books b ON b.author_id = a.id
LEFT JOIN loans l ON l.book_id = b.id
GROUP BY a.id
ORDER BY loans_count DESC, a.name
LIMIT 3;

-- 4. Читатели, которые ни разу не брали книг
SELECT p.full_name, u.email
FROM users u
JOIN profiles p ON p.user_id = u.id
WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.user_id = u.id)
ORDER BY p.full_name;

-- 5. Статистика по жанрам: сколько книг и сколько выдач
SELECT g.name AS genre,
       count(DISTINCT bg.book_id) AS books_count,
       count(l.id) AS loans_count
FROM genres g
LEFT JOIN book_genres bg ON bg.genre_id = g.id
LEFT JOIN loans l ON l.book_id = bg.book_id
GROUP BY g.id
ORDER BY loans_count DESC, g.name;

-- 6. Пагинация каталога: страница 2 по 10 книг, общее число строк приходит в каждой строке (оконная функция)
SELECT b.id, b.title, a.name AS author, count(*) OVER () AS total
FROM books b
JOIN authors a ON a.id = b.author_id
ORDER BY b.title, b.id
LIMIT 10 OFFSET 10;

-- 7. Книги, которые можно взять прямо сейчас (есть свободный экземпляр)
SELECT b.title, b.copies_total - count(l.id) AS free_copies
FROM books b
LEFT JOIN loans l ON l.book_id = b.id AND l.returned_at IS NULL
GROUP BY b.id
HAVING b.copies_total - count(l.id) > 0
ORDER BY free_copies DESC, b.title;

-- 8. Средний срок чтения возвращённых книг по авторам (в днях)
SELECT a.name, round(avg(l.returned_at - l.issued_at), 1) AS avg_days, count(*) AS returned_loans
FROM loans l
JOIN books b ON b.id = l.book_id
JOIN authors a ON a.id = b.author_id
WHERE l.returned_at IS NOT NULL
GROUP BY a.id
ORDER BY avg_days DESC;

-- 9. Читатели, у которых сейчас на руках больше одной книги
SELECT p.full_name, count(*) AS books_on_hands
FROM loans l
JOIN profiles p ON p.user_id = l.user_id
WHERE l.returned_at IS NULL
GROUP BY p.user_id
HAVING count(*) > 1
ORDER BY books_on_hands DESC, p.full_name;

-- 10. Самые популярные книги с местом в рейтинге (оконная функция RANK, одинаковые значения делят место)
SELECT title, loans_count, rank() OVER (ORDER BY loans_count DESC) AS place
FROM (
    SELECT b.title, count(l.id) AS loans_count
    FROM books b
    LEFT JOIN loans l ON l.book_id = b.id
    GROUP BY b.id
) t
ORDER BY place, title
LIMIT 5;

-- 11. Поиск по названию или автору без учёта регистра
SELECT b.title, a.name AS author
FROM books b
JOIN authors a ON a.id = b.author_id
WHERE b.title ILIKE '%война%' OR a.name ILIKE '%война%'
ORDER BY b.title;

-- 12. История выдач одного читателя, новые сверху (запрос из профиля)
SELECT b.title, l.issued_at, l.due_at, l.returned_at,
       CASE WHEN l.returned_at IS NOT NULL THEN 'возвращена'
            WHEN l.due_at < CURRENT_DATE THEN 'просрочена'
            ELSE 'на руках' END AS status
FROM loans l
JOIN books b ON b.id = l.book_id
WHERE l.user_id = 2
ORDER BY l.issued_at DESC;
