"""
database.py
Thin SQLite connection helper shared by the whole backend.

Why plain sqlite3 instead of an ORM: the project only needs three small,
well-defined tables, so a lightweight raw-SQL layer keeps the dependency
list short (no SQLAlchemy / database server required) while still being
trivial to swap out later if the app grows.
"""

import os
import sqlite3
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # backend/
# APP_DB_PATH lets tests (and deployments) point at a different SQLite file
# without touching the default development database.
DB_PATH = os.environ.get("APP_DB_PATH", os.path.join(BASE_DIR, "database", "app.db"))
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    """Context manager yielding a connection and committing/closing automatically."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Create tables from schema.sql if they do not already exist."""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema = f.read()
    conn = get_connection()
    try:
        conn.executescript(schema)
        conn.commit()
    finally:
        conn.close()
