"""
routes/history.py
- GET /api/history       -> summary list of the logged-in user's past checks
- GET /api/history/<id>  -> full detail of one check (same shape result.html expects)

Every query is scoped to g.user["id"], so a user can only ever see their own
history — this is what makes "on logging in, all history is visible" true
per-account rather than globally.
"""

import json

from flask import Blueprint, g, jsonify

from backend.models.database_models import get_check_detail, get_history_for_user
from backend.routes.auth import require_auth

history_bp = Blueprint("history", __name__, url_prefix="/api/history")


@history_bp.route("", methods=["GET"])
@require_auth
def history():
    rows = get_history_for_user(g.user["id"])
    for r in rows:
        r["symptoms"] = json.loads(r.pop("symptoms_json"))
    return jsonify({"history": rows}), 200


@history_bp.route("/<int:check_id>", methods=["GET"])
@require_auth
def history_detail(check_id):
    detail = get_check_detail(check_id, g.user["id"])
    if not detail:
        return jsonify({"error": "Check not found"}), 404
    return jsonify(detail), 200
