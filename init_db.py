"""Один раз: python init_db.py — создаёт таблицы users и todos."""

from db import get_db_connection

USERS_DDL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'
);
"""

TODOS_DDL = """
CREATE TABLE IF NOT EXISTS todos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    completed INTEGER NOT NULL DEFAULT 0
);
"""


def bootstrap_db(*, quiet: bool = False) -> None:
    conn = get_db_connection()
    try:
        conn.execute(USERS_DDL)
        conn.execute(TODOS_DDL)
        conn.commit()
        if not quiet:
            print("SQLite ready: tables users, todos", flush=True)
    finally:
        conn.close()


if __name__ == "__main__":
    bootstrap_db()
