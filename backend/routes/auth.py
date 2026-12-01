"""
routes/auth.py
Registration, login, and the JWT-based require_auth decorator used by every
other protected route in the app.

Patients and doctors both register through the same endpoint with a `role`
field ("patient" or "doctor"). The role is embedded in the JWT so protected
routes can read it without an extra DB lookup.
"""

import os
from functools import wraps

import jwt
from flask import Blueprint, g, jsonify, request

from backend.models.database_models import create_user, get_user_by_email, verify_password

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

JWT_SECRET = os.environ.get("JWT_SECRET", "dev-secret-change-me")  # override in production via env var
JWT_ALGORITHM = "HS256"
TOKEN_TTL_SECONDS = 60 * 60 * 24 * 7  # 7 days

VALID_ROLES = {"patient", "doctor"}


def _issue_token(user):
    import time

    payload = {
        "sub": user["id"],
        "name": user["name"],
        "role": user["role"],
        "iat": int(time.time()),
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def require_auth(fn):
    """Decorator: validates the Bearer token and sets g.user = {id, name, role}."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401
        token = header.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Session expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid session token"}), 401

        g.user = {"id": payload["sub"], "name": payload["name"], "role": payload["role"]}
        return fn(*args, **kwargs)

    return wrapper


@auth_bp.route("/register", methods=["POST"])
def register():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    role = (body.get("role") or "").strip().lower()

    if not name or not email or not password:
        return jsonify({"error": "name, email and password are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if role not in VALID_ROLES:
        return jsonify({"error": "role must be 'patient' or 'doctor'"}), 400
    if get_user_by_email(email):
        return jsonify({"error": "An account with this email already exists"}), 409

    user_id = create_user(name, email, password, role)
    user = {"id": user_id, "name": name, "role": role}
    token = _issue_token(user)
    return jsonify({"token": token, "user": user}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    body = request.get_json(silent=True) or {}
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    user = get_user_by_email(email)
    if not user or not verify_password(password, user["password_hash"], user["salt"]):
        return jsonify({"error": "Invalid email or password"}), 401

    public_user = {"id": user["id"], "name": user["name"], "role": user["role"]}
    token = _issue_token(public_user)
    return jsonify({"token": token, "user": public_user}), 200


@auth_bp.route("/me", methods=["GET"])
@require_auth
def me():
    return jsonify({"user": g.user}), 200
