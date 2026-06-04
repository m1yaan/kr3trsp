from db import db_session


def add_todo(title: str, description: str) -> dict:
    with db_session() as cur:
        cur.execute(
            "INSERT INTO todos (title, description, completed) VALUES (?, ?, 0)",
            (title, description),
        )
        todo_id = cur.lastrowid
        cur.execute(
            "SELECT id, title, description, completed FROM todos WHERE id = ?",
            (todo_id,),
        )
        row = cur.fetchone()
    return _row_to_dict(row)


def load_todo(todo_id: int) -> dict | None:
    with db_session() as cur:
        cur.execute(
            "SELECT id, title, description, completed FROM todos WHERE id = ?",
            (todo_id,),
        )
        row = cur.fetchone()
    return _row_to_dict(row) if row else None


def patch_todo(
    todo_id: int,
    title: str,
    description: str,
    completed: bool,
) -> dict | None:
    with db_session() as cur:
        cur.execute(
            """
            UPDATE todos
            SET title = ?, description = ?, completed = ?
            WHERE id = ?
            """,
            (title, description, int(completed), todo_id),
        )
        if cur.rowcount == 0:
            return None
        cur.execute(
            "SELECT id, title, description, completed FROM todos WHERE id = ?",
            (todo_id,),
        )
        row = cur.fetchone()
    return _row_to_dict(row)


def remove_todo(todo_id: int) -> bool:
    with db_session() as cur:
        cur.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        return cur.rowcount > 0


def _row_to_dict(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }
