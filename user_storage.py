import secrets

from db import db_session, get_db_connection
from passwords import check_hash, make_hash


def username_taken(username: str) -> bool:
    with db_session() as cur:
        cur.execute("SELECT username FROM users")
        rows = cur.fetchall()
    for row in rows:
        if secrets.compare_digest(row["username"], username):
            return True
    return False


def insert_hashed_user(username: str, password: str, role: str) -> None:
    with db_session() as cur:
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, make_hash(password), role),
        )


def insert_plain_user(username: str, password: str) -> None:
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password),
        )
        conn.commit()
    finally:
        conn.close()


def fetch_user(username: str) -> tuple[str, str, str] | None:
    with db_session() as cur:
        cur.execute("SELECT username, password, role FROM users")
        rows = cur.fetchall()
    for row in rows:
        if secrets.compare_digest(row["username"], username):
            return row["username"], row["password"], row["role"]
    return None


def verify_db_login(username: str, password: str) -> tuple[str, str] | None:
    row = fetch_user(username)
    if row is None:
        return None
    stored_name, stored_pass, role = row
    if not check_hash(password, stored_pass):
        return None
    return stored_name, role
