"""routes/urgency.py — stateless urgency-classification endpoint."""

from flask import Blueprint, jsonify, request

from backend.services.urgency_service import classify_urgency

urgency_bp = Blueprint("urgency", __name__, url_prefix="/api/urgency")


@urgency_bp.route("", methods=["POST"])
def urgency():
    body = request.get_json(silent=True) or {}
    symptoms = body.get("symptoms") or []
    predictions = body.get("predictions") or []
    if not isinstance(symptoms, list) or not symptoms:
        return jsonify({"error": "symptoms must be a non-empty list of strings"}), 400

    return jsonify(classify_urgency(symptoms, predictions)), 200
