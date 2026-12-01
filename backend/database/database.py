
import os
import sqlite3
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.environ.get(
    "APP_DB_PATH",
    os.path.join(BASE_DIR, "database", "app.db")
)

SQLITE_SCHEMA = os.path.join(BASE_DIR, "database", "schema.sql")
POSTGRES_SCHEMA = os.path.join(BASE_DIR, "database", "schema_postgres.sql")

DATABASE_URL = os.environ.get("DATABASE_URL")


def get_connection():
    if DATABASE_URL:
        import psycopg
        from psycopg.rows import dict_row

        return psycopg.connect(DATABASE_URL, row_factory=dict_row)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    if DATABASE_URL:
        schema_path = POSTGRES_SCHEMA
    else:
        schema_path = SQLITE_SCHEMA

    with open(schema_path, "r", encoding="utf-8") as f:
        schema = f.read()

    conn = get_connection()

    try:
        if DATABASE_URL:
            for statement in schema.split(";"):
                if statement.strip():
                    conn.execute(statement)
        else:
            conn.executescript(schema)

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
