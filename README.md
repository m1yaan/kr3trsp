# Петров Михаил Валентинович контрольная работа №3

FastAPI-приложение по заданиям 6.1–8.2 (аутентификация, JWT, RBAC, SQLite, Todo CRUD).

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python init_db.py
```

## Запуск

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

## Переменные окружения

Скопируйте `.env.example` в `.env`. Основные: `MODE` (DEV/PROD), `DOCS_USER`, `DOCS_PASSWORD`, `SQLITE_PATH`, `JWT_SECRET`, `BASIC_LOGIN_USER`, `BASIC_LOGIN_PASSWORD`.

## Проверка (curl)

**6.1** — базовая аутентификация:

```bash
curl -u admin:secret http://127.0.0.1:8000/basic/login
```

**6.2** — регистрация и логин в памяти:

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"correctpass"}' \
  http://127.0.0.1:8000/memory/register
curl -u user1:correctpass http://127.0.0.1:8000/memory/login
```

**6.3** — документация (DEV):

```bash
curl -u docs_admin:docs_secret http://127.0.0.1:8000/docs
```

В PROD (`MODE=PROD`) `/docs` вернёт 404.

**6.5** — JWT:

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"qwerty123","role":"user"}' \
  http://127.0.0.1:8000/register
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"qwerty123"}' \
  http://127.0.0.1:8000/login
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8000/protected_resource
```

**8.1** — регистрация в SQLite (пароль без хеша):

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"test_user","password":"12345"}' \
  http://127.0.0.1:8000/sqlite/register
```

**8.2** — Todo:

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"title":"Buy groceries","description":"Milk, eggs"}' \
  http://127.0.0.1:8000/todos
curl http://127.0.0.1:8000/todos/1
```

## Структура

- `main.py` — маршруты
- `schemas.py` — Pydantic-модели
- `db.py`, `init_db.py` — SQLite
- `memory_users.py`, `passwords.py`, `jwt_auth.py`, `basic_auth.py` — безопасность
- `user_storage.py`, `todo_storage.py` — работа с БД
- `rbac.py` — роли и права
