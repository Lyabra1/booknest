-- BookNest, лабораторная 8A: тестовые данные. Запуск: psql -d booknest -f db/seed.sql
-- Даты выдач считаются от текущей даты, поэтому в любой день есть и возвращённые, и просроченные выдачи.

BEGIN;

INSERT INTO authors (name) VALUES
  ('Лев Толстой'),
  ('Фёдор Достоевский'),
  ('Антон Чехов'),
  ('Айзек Азимов'),
  ('Рэй Брэдбери');

INSERT INTO genres (name) VALUES
  ('Роман'),
  ('Драма'),
  ('Рассказ'),
  ('Научная фантастика'),
  ('Антиутопия');

INSERT INTO books (title, author_id, year, isbn, copies_total) VALUES
  ('Война и мир', 1, 1869, '9780001000001', 3),
  ('Анна Каренина', 1, 1878, '9780001079199', 2),
  ('Воскресение', 1, 1899, '9780001158382', 1),
  ('Детство', 1, 1852, '9780001237575', 1),
  ('Казаки', 1, 1863, '9780001316768', 1),
  ('Смерть Ивана Ильича', 1, 1886, '9780001395954', 2),
  ('Преступление и наказание', 2, 1866, '9780001475144', 3),
  ('Идиот', 2, 1869, '9780001554337', 2),
  ('Братья Карамазовы', 2, 1880, '9780001633520', 2),
  ('Бесы', 2, 1872, '9780001712713', 1),
  ('Игрок', 2, 1867, '9780001791909', 1),
  ('Белые ночи', 2, 1848, '9780001871090', 1),
  ('Вишнёвый сад', 3, 1904, '9780001950283', 2),
  ('Чайка', 3, 1896, '9780002029476', 1),
  ('Три сестры', 3, 1901, '9780002108669', 1),
  ('Дама с собачкой', 3, 1899, '9780002187855', 1),
  ('Палата № 6', 3, 1892, '9780002267045', 1),
  ('Каштанка', 3, 1887, '9780002346238', 1),
  ('Основание', 4, 1951, '9780002425421', 3),
  ('Основание и Империя', 4, 1952, '9780002504614', 2),
  ('Второе Основание', 4, 1953, '9780002583800', 2),
  ('Я, робот', 4, 1950, '9780002662994', 2),
  ('Стальные пещеры', 4, 1954, '9780002742184', 1),
  ('Конец Вечности', 4, 1955, '9780002821377', 1),
  ('451 градус по Фаренгейту', 5, 1953, '9780002900560', 3),
  ('Марсианские хроники', 5, 1950, '9780002979757', 2),
  ('Вино из одуванчиков', 5, 1957, '9780003058949', 1),
  ('Человек в картинках', 5, 1951, '9780003138139', 1),
  ('Надвигается беда', 5, 1962, '9780003217322', 1),
  ('Лето, прощай', 5, 2006, '9780003296518', 1);

INSERT INTO book_genres (book_id, genre_id) VALUES
  (1, 1),
  (2, 1),
  (2, 2),
  (3, 1),
  (4, 1),
  (5, 1),
  (6, 3),
  (7, 1),
  (8, 1),
  (9, 1),
  (10, 1),
  (11, 1),
  (12, 3),
  (13, 2),
  (14, 2),
  (15, 2),
  (16, 3),
  (17, 3),
  (18, 3),
  (19, 4),
  (20, 4),
  (21, 4),
  (22, 4),
  (22, 3),
  (23, 4),
  (24, 4),
  (25, 5),
  (25, 4),
  (26, 4),
  (27, 1),
  (28, 4),
  (28, 3),
  (29, 4),
  (30, 1);

-- password_hash: учебная заглушка (настоящее хеширование будет в ЛР 9)
INSERT INTO users (email, password_hash, role) VALUES
  ('anna.ivanova@booknest.kz', 'stub-hash-1', 'reader'),
  ('boris.sidorov@booknest.kz', 'stub-hash-2', 'reader'),
  ('vera.petrova@booknest.kz', 'stub-hash-3', 'reader'),
  ('gleb.smirnov@booknest.kz', 'stub-hash-4', 'reader'),
  ('daria.kuznetsova@booknest.kz', 'stub-hash-5', 'reader'),
  ('egor.popov@booknest.kz', 'stub-hash-6', 'reader'),
  ('zhanna.volkova@booknest.kz', 'stub-hash-7', 'reader'),
  ('ilya.morozov@booknest.kz', 'stub-hash-8', 'reader'),
  ('katya.lebedeva@booknest.kz', 'stub-hash-9', 'librarian'),
  ('admin@booknest.kz', 'stub-hash-10', 'admin');

INSERT INTO profiles (user_id, full_name, phone, birth_date) VALUES
  (1, 'Анна Иванова', '+7 701 100 00 01', '1999-03-14'),
  (2, 'Борис Сидоров', '+7 701 100 00 02', '2001-07-02'),
  (3, 'Вера Петрова', '+7 701 100 00 03', '1998-11-23'),
  (4, 'Глеб Смирнов', NULL, '2000-01-30'),
  (5, 'Дарья Кузнецова', '+7 701 100 00 05', '2002-05-19'),
  (6, 'Егор Попов', '+7 701 100 00 06', NULL),
  (7, 'Жанна Волкова', '+7 701 100 00 07', '1997-09-09'),
  (8, 'Илья Морозов', '+7 701 100 00 08', '2003-12-01'),
  (9, 'Катя Лебедева', NULL, '1996-04-27'),
  (10, 'Администратор BookNest', NULL, NULL);

-- 20 выдач: часть возвращена (returned_at задан), часть на руках, из них часть просрочена (due_at в прошлом)
INSERT INTO loans (book_id, user_id, issued_at, due_at, returned_at) VALUES
  (1, 1, CURRENT_DATE - 60, CURRENT_DATE - 46, CURRENT_DATE - 50),
  (7, 1, CURRENT_DATE - 40, CURRENT_DATE - 26, CURRENT_DATE - 30),
  (19, 2, CURRENT_DATE - 55, CURRENT_DATE - 41, CURRENT_DATE - 45),
  (25, 2, CURRENT_DATE - 10, CURRENT_DATE + 4, NULL),
  (13, 3, CURRENT_DATE - 35, CURRENT_DATE - 21, CURRENT_DATE - 22),
  (9, 3, CURRENT_DATE - 20, CURRENT_DATE - 6, NULL),
  (22, 4, CURRENT_DATE - 70, CURRENT_DATE - 56, CURRENT_DATE - 60),
  (2, 4, CURRENT_DATE - 15, CURRENT_DATE - 1, NULL),
  (14, 5, CURRENT_DATE - 25, CURRENT_DATE - 11, CURRENT_DATE - 12),
  (7, 5, CURRENT_DATE - 5, CURRENT_DATE + 9, NULL),
  (20, 6, CURRENT_DATE - 45, CURRENT_DATE - 31, CURRENT_DATE - 33),
  (26, 6, CURRENT_DATE - 18, CURRENT_DATE - 4, NULL),
  (3, 7, CURRENT_DATE - 8, CURRENT_DATE + 6, NULL),
  (10, 7, CURRENT_DATE - 50, CURRENT_DATE - 36, CURRENT_DATE - 40),
  (19, 8, CURRENT_DATE - 30, CURRENT_DATE - 16, CURRENT_DATE - 20),
  (28, 8, CURRENT_DATE - 12, CURRENT_DATE + 2, NULL),
  (1, 9, CURRENT_DATE - 65, CURRENT_DATE - 51, CURRENT_DATE - 52),
  (16, 3, CURRENT_DATE - 3, CURRENT_DATE + 11, NULL),
  (25, 1, CURRENT_DATE - 100, CURRENT_DATE - 86, CURRENT_DATE - 90),
  (21, 2, CURRENT_DATE - 2, CURRENT_DATE + 12, NULL);

COMMIT;
