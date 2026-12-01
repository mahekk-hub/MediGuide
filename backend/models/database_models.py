
import hashlib
import json
import os
from typing import Optional

from backend.database.database import get_db, DATABASE_URL

PBKDF2_ITERATIONS = 150_000


def execute(conn, query, params=()):
    if DATABASE_URL:
        query = query.replace("?", "%s")
    return conn.execute(query, params)


def hash_password(password: str, salt: Optional[bytes] = None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return digest.hex(), salt.hex()


def verify_password(password: str, password_hash: str, salt_hex: str) -> bool:
    salt = bytes.fromhex(salt_hex)
    digest, _ = hash_password(password, salt)
    return digest == password_hash


# Users

def create_user(name: str, email: str, password: str, role: str) -> int:
    password_hash, salt = hash_password(password)

    with get_db() as conn:
        query = """
            INSERT INTO users (name, email, password_hash, salt, role)
            VALUES (?, ?, ?, ?, ?)
        """

        if DATABASE_URL:
            query += " RETURNING id"

        cur = execute(
            conn, query,
            (name, email.lower().strip(), password_hash, salt, role)
        )

        if DATABASE_URL:
            return cur.fetchone()["id"]

        return cur.lastrowid


def get_user_by_email(email: str):
    with get_db() as conn:
        row = execute(
            conn, "SELECT * FROM users WHERE email = ?",
            (email.lower().strip(),)
        ).fetchone()

        return dict(row) if row else None


def get_user_by_id(user_id: int):
    with get_db() as conn:
        row = execute(
            conn, "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()

        return dict(row) if row else None


# Checks and predictions

def create_check(user_id: int, symptoms, location, urgency_level,
                 urgency_text, specialist, predictions, hospitals) -> int:

    top = predictions[0] if predictions else None

    with get_db() as conn:
        query = """
            INSERT INTO checks
            (user_id, symptoms_json, location, urgency_level, urgency_text,
             specialist, top_disease, top_confidence, hospitals_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        if DATABASE_URL:
            query += " RETURNING id"

        cur = execute(
            conn, query,
            (
                user_id,
                json.dumps(symptoms),
                location,
                urgency_level,
                urgency_text,
                specialist,
                top["disease"] if top else None,
                top["confidence"] if top else None,
                json.dumps(hospitals),
            )
        )

        if DATABASE_URL:
            check_id = cur.fetchone()["id"]
        else:
            check_id = cur.lastrowid

        for i, pred in enumerate(predictions):
            execute(
                conn,
                """INSERT INTO predictions
                   (check_id, disease, confidence, rank)
                   VALUES (?, ?, ?, ?)""",
                (check_id, pred["disease"], pred["confidence"], i)
            )

        return check_id


def get_history_for_user(user_id: int):
    with get_db() as conn:
        rows = execute(
            conn,
            """SELECT id, symptoms_json, urgency_level, specialist,
                      top_disease, top_confidence, created_at
               FROM checks WHERE user_id = ?
               ORDER BY created_at DESC""",
            (user_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_check_detail(check_id: int, user_id: int):
    with get_db() as conn:
        check = execute(
            conn,
            "SELECT * FROM checks WHERE id = ? AND user_id = ?",
            (check_id, user_id)
        ).fetchone()

        if not check:
            return None

        check = dict(check)

        preds = execute(
            conn,
            """SELECT disease, confidence FROM predictions
               WHERE check_id = ? ORDER BY rank""",
            (check_id,)
        ).fetchall()

        check["symptoms"] = json.loads(check.pop("symptoms_json"))
        check["hospitals"] = json.loads(check.pop("hospitals_json") or "[]")
        check["predictions"] = [dict(pred) for pred in preds]

        return check
