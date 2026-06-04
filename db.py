import sqlite3
from collections.abc import Generator
from contextlib import contextmanager

from settings import cfg


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(cfg.sqlite_path)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db_session() -> Generator[sqlite3.Cursor, None, None]:
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
