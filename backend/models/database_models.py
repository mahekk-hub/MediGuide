"""
database_models.py
Data-access functions for the three SQLite tables: users, checks, predictions.
Kept as plain functions (rather than a class-based ORM) so each route/service
can call exactly the query it needs without extra abstraction.
"""

import hashlib
import json
import os
from typing import Optional

from backend.database.database import get_db

PBKDF2_ITERATIONS = 150_000


# ---------------------------------------------------------------------------
# Password hashing (stdlib only — no external bcrypt dependency required)
# ---------------------------------------------------------------------------
def hash_password(password: str, salt: Optional[bytes] = None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return digest.hex(), salt.hex()


def verify_password(password: str, password_hash: str, salt_hex: str) -> bool:
    salt = bytes.fromhex(salt_hex)
    digest, _ = hash_password(password, salt)
    return digest == password_hash


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
def create_user(name: str, email: str, password: str, role: str) -> int:
    password_hash, salt = hash_password(password)
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash, salt, role) VALUES (?, ?, ?, ?, ?)",
            (name, email.lower().strip(), password_hash, salt, role),
        )
        return cur.lastrowid


def get_user_by_email(email: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email.lower().strip(),)
        ).fetchone()
        return dict(row) if row else None


def get_user_by_id(user_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


# ---------------------------------------------------------------------------
# Checks + predictions
# ---------------------------------------------------------------------------
def create_check(user_id: int, symptoms, location, urgency_level, urgency_text,
                  specialist, predictions, hospitals) -> int:
    """
    predictions: list of {"disease": str, "confidence": int} already ranked (index 0 = top).
    hospitals:   list of hospital dicts shown to the user for this check (stored as a snapshot).
    """
    top = predictions[0] if predictions else None
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO checks
               (user_id, symptoms_json, location, urgency_level, urgency_text,
                specialist, top_disease, top_confidence, hospitals_json)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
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
            ),
        )
        check_id = cur.lastrowid
        for i, pred in enumerate(predictions):
            conn.execute(
                "INSERT INTO predictions (check_id, disease, confidence, rank) VALUES (?, ?, ?, ?)",
                (check_id, pred["disease"], pred["confidence"], i),
            )
        return check_id


def get_history_for_user(user_id: int):
    """Summary rows for the history list page — newest first."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT id, symptoms_json, urgency_level, specialist, top_disease,
                      top_confidence, created_at
               FROM checks WHERE user_id = ? ORDER BY created_at DESC""",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_check_detail(check_id: int, user_id: int):
    """Full detail for one check, scoped to the owning user so users can't read each other's data."""
    with get_db() as conn:
        check = conn.execute(
            "SELECT * FROM checks WHERE id = ? AND user_id = ?", (check_id, user_id)
        ).fetchone()
        if not check:
            return None
        check = dict(check)
        preds = conn.execute(
            "SELECT disease, confidence FROM predictions WHERE check_id = ? ORDER BY rank",
            (check_id,),
        ).fetchall()
        check["symptoms"] = json.loads(check.pop("symptoms_json"))
        check["hospitals"] = json.loads(check.pop("hospitals_json") or "[]")
        check["predictions"] = [dict(p) for p in preds]
        return check
