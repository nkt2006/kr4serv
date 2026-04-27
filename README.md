# Контрольная работа №4 (FastAPI)

Репозиторий закрывает задания `9.1`, `10.1`, `10.2`, `11.1`, `11.2`.

## Что реализовано

- Настроен Alembic и подготовлены 2 миграции для `Product`:
  - `20260427_0001` - создание таблицы `products` (`id`, `title`, `price`, `count`)
  - `20260427_0002` - добавление поля `description` (`NOT NULL`)
- Добавлен SQL-скрипт `scripts/seed_products_after_first_migration.sql` для шага, где после первой миграции в таблицу вносятся 2 записи.
- Реализована пользовательская обработка ошибок:
  - `CustomExceptionA` (409)
  - `CustomExceptionB` (404)
- Реализована пользовательская обработка `RequestValidationError` с единым форматом ответа.
- Добавлены endpoint'ы для заданий 11.1/11.2 (`POST /users`, `GET /users/{id}`, `DELETE /users/{id}`) с in-memory хранилищем.
- Написаны синхронные и асинхронные тесты (`TestClient`, `pytest-asyncio`, `httpx.AsyncClient`, `ASGITransport`, `Faker`) с изоляцией состояния.

## Установка зависимостей

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск приложения

```bash
uvicorn app.main:app --reload
```

## Проверка миграций (задание 9.1)

```bash
alembic upgrade 20260427_0001
sqlite3 app.db < scripts/seed_products_after_first_migration.sql
alembic upgrade head
```

Проверить структуру таблицы:

```bash
sqlite3 app.db ".schema products"
sqlite3 app.db "SELECT id, title, price, count, description FROM products;"
```

## Проверка основной функциональности

Примеры запросов:

```bash
curl -s "http://127.0.0.1:8000/exceptions/a?value=-1"
curl -s "http://127.0.0.1:8000/exceptions/b/999"
curl -s -X POST "http://127.0.0.1:8000/validate-user" \
  -H "Content-Type: application/json" \
  -d '{"username":"u1","age":18,"email":"bad","password":"123"}'
```

## Запуск тестов

```bash
pytest -q
```

Отдельно только асинхронные тесты:

```bash
pytest -q tests/test_users_async.py
```
