# BookNest API (Лаба 7)

REST API на FastAPI: книги и авторы, CRUD, фильтры и пагинация. Данные хранятся в памяти.

## Запуск (из папки backend)

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

Swagger UI: http://127.0.0.1:8000/docs
Проверка работоспособности: http://127.0.0.1:8000/health

## Проверки

pytest
ruff check .

## Экспорт openapi.json

python scripts/export_openapi.py