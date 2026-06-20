import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from config import settings
from texts import STATUS_NEW


def get_connection() -> sqlite3.Connection:
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                language TEXT NOT NULL,
                is_anonymous INTEGER NOT NULL,
                full_name TEXT,
                phone TEXT,
                department TEXT NOT NULL,
                category TEXT NOT NULL,
                text TEXT NOT NULL,
                status TEXT NOT NULL,
                admin_reply TEXT,
                satisfaction_rating INTEGER,
                satisfaction_created_at TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        ensure_column(connection, "satisfaction_rating", "INTEGER")
        ensure_column(connection, "satisfaction_created_at", "TEXT")
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                language TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS bot_roles (
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (user_id, role)
            )
            """
        )
        connection.commit()


def ensure_column(connection: sqlite3.Connection, column_name: str, column_type: str) -> None:
    columns = {
        row["name"]
        for row in connection.execute("PRAGMA table_info(requests)").fetchall()
    }
    if column_name not in columns:
        connection.execute(f"ALTER TABLE requests ADD COLUMN {column_name} {column_type}")


def now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat()


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row else None


def add_request(
    *,
    user_id: int,
    language: str,
    is_anonymous: bool,
    full_name: str | None,
    phone: str | None,
    department: str,
    category: str,
    text: str,
) -> int:
    created_at = now_iso()
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO requests (
                user_id, language, is_anonymous, full_name, phone, department,
                category, text, status, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                language,
                1 if is_anonymous else 0,
                full_name,
                phone,
                department,
                category,
                text,
                STATUS_NEW,
                created_at,
                created_at,
            ),
        )
        connection.commit()
        return int(cursor.lastrowid)


def get_request(request_id: int) -> dict[str, Any] | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM requests WHERE id = ?",
            (request_id,),
        ).fetchone()
    return row_to_dict(row)


def get_user_language(user_id: int) -> str | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT language FROM user_settings WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    return row["language"] if row else None


def set_user_language(user_id: int, language: str) -> None:
    updated_at = now_iso()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO user_settings (user_id, language, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                language = excluded.language,
                updated_at = excluded.updated_at
            """,
            (user_id, language, updated_at),
        )
        connection.commit()


def add_bot_role(user_id: int, role: str) -> None:
    created_at = now_iso()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO bot_roles (user_id, role, created_at)
            VALUES (?, ?, ?)
            """,
            (user_id, role, created_at),
        )
        connection.commit()


def remove_bot_role(user_id: int, role: str) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM bot_roles WHERE user_id = ? AND role = ?",
            (user_id, role),
        )
        connection.commit()
        return cursor.rowcount > 0


def get_role_ids(role: str) -> set[int]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT user_id FROM bot_roles WHERE role = ? ORDER BY user_id",
            (role,),
        ).fetchall()
    return {row["user_id"] for row in rows}


def set_request_status(request_id: int, status: str) -> None:
    with get_connection() as connection:
        connection.execute(
            "UPDATE requests SET status = ?, updated_at = ? WHERE id = ?",
            (status, now_iso(), request_id),
        )
        connection.commit()


def set_request_admin_reply(request_id: int, reply: str, status: str) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE requests
            SET admin_reply = ?, status = ?, updated_at = ?
            WHERE id = ?
            """,
            (reply, status, now_iso(), request_id),
        )
        connection.commit()


def set_satisfaction_rating(request_id: int, rating: int) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE requests
            SET satisfaction_rating = ?, satisfaction_created_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (rating, now_iso(), now_iso(), request_id),
        )
        connection.commit()


def count_grouped(field: str, since: str) -> dict[str, int]:
    allowed_fields = {"status", "department", "category"}
    if field not in allowed_fields:
        raise ValueError(f"Unsupported field: {field}")

    with get_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT {field} AS name, COUNT(*) AS count
            FROM requests
            WHERE created_at >= ?
            GROUP BY {field}
            ORDER BY count DESC, name ASC
            """,
            (since,),
        ).fetchall()
    return {row["name"]: row["count"] for row in rows}


def get_weekly_stats() -> dict[str, Any]:
    since = (datetime.utcnow() - timedelta(days=7)).replace(microsecond=0).isoformat()

    with get_connection() as connection:
        total = connection.execute(
            "SELECT COUNT(*) FROM requests WHERE created_at >= ?",
            (since,),
        ).fetchone()[0]
        anonymous = connection.execute(
            "SELECT COUNT(*) FROM requests WHERE created_at >= ? AND is_anonymous = 1",
            (since,),
        ).fetchone()[0]
        public = connection.execute(
            "SELECT COUNT(*) FROM requests WHERE created_at >= ? AND is_anonymous = 0",
            (since,),
        ).fetchone()[0]
        rating_summary = connection.execute(
            """
            SELECT COUNT(*) AS rated_count, AVG(satisfaction_rating) AS average_rating
            FROM requests
            WHERE satisfaction_created_at >= ? AND satisfaction_rating IS NOT NULL
            """,
            (since,),
        ).fetchone()
        rating_rows = connection.execute(
            """
            SELECT satisfaction_rating AS rating, COUNT(*) AS count
            FROM requests
            WHERE satisfaction_created_at >= ? AND satisfaction_rating IS NOT NULL
            GROUP BY satisfaction_rating
            ORDER BY satisfaction_rating ASC
            """,
            (since,),
        ).fetchall()

    return {
        "total": total,
        "anonymous": anonymous,
        "public": public,
        "statuses": count_grouped("status", since),
        "departments": count_grouped("department", since),
        "categories": count_grouped("category", since),
        "rated_count": rating_summary["rated_count"],
        "average_rating": rating_summary["average_rating"],
        "rating_counts": {row["rating"]: row["count"] for row in rating_rows},
    }
