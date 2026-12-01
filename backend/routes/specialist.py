"""routes/specialist.py — stateless specialist-recommendation endpoint."""

from flask import Blueprint, jsonify, request

from backend.services.specialist_service import recommend_specialist

specialist_bp = Blueprint("specialist", __name__, url_prefix="/api/specialist")


@specialist_bp.route("", methods=["POST"])
def specialist():
    body = request.get_json(silent=True) or {}
    predictions = body.get("predictions") or []
    if not isinstance(predictions, list):
        return jsonify({"error": "predictions must be a list"}), 400

    return jsonify({"specialist": recommend_specialist(predictions)}), 200
