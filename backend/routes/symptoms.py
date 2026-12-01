"""
routes/symptoms.py
- GET  /api/symptoms/suggestions  -> common symptoms for the autocomplete UI
- POST /api/symptoms/check        -> runs prediction -> specialist -> urgency
                                      -> hospitals in one request, persists the
                                      result to the database, returns it

This is the main entry point the frontend's "Check symptoms" button calls.
The individual /api/predict, /api/specialist, /api/urgency, /api/hospitals
routes remain available independently (for testing or future reuse), but
this endpoint calls the service functions directly for a single efficient
round trip, and is the only one that requires auth + writes to the DB.
"""

from flask import Blueprint, g, jsonify, request

from backend.models.disease_model import all_symptom_vocabulary
from backend.models.database_models import create_check
from backend.routes.auth import require_auth
from backend.services.disease_service import predict_diseases
from backend.services.hospital_service import recommend_hospitals
from backend.services.specialist_service import recommend_specialist
from backend.services.urgency_service import classify_urgency

symptoms_bp = Blueprint("symptoms", __name__, url_prefix="/api/symptoms")

MAX_SYMPTOMS = 10


@symptoms_bp.route("/suggestions", methods=["GET"])
def suggestions():
    return jsonify({"suggestions": all_symptom_vocabulary()}), 200


@symptoms_bp.route("/check", methods=["POST"])
@require_auth
def check():
    body = request.get_json(silent=True) or {}
    symptoms = body.get("symptoms") or []
    location = (body.get("location") or "").strip()

    if not isinstance(symptoms, list) or not symptoms:
        return jsonify({"error": "symptoms must be a non-empty list of strings"}), 400
    symptoms = [s.strip().lower() for s in symptoms if s and s.strip()][:MAX_SYMPTOMS]
    if not symptoms:
        return jsonify({"error": "symptoms must be a non-empty list of strings"}), 400

    predictions = predict_diseases(symptoms)
    specialist = recommend_specialist(predictions)
    urgency = classify_urgency(symptoms, predictions)
    hospitals = recommend_hospitals(specialist, urgency["level"])

    check_id = create_check(
        user_id=g.user["id"],
        symptoms=symptoms,
        location=location,
        urgency_level=urgency["level"],
        urgency_text=urgency["text"],
        specialist=specialist,
        predictions=predictions,
        hospitals=hospitals,
    )

    return (
        jsonify(
            {
                "check_id": check_id,
                "symptoms": symptoms,
                "predictions": predictions,
                "specialist": specialist,
                "urgency": urgency,
                "hospitals": hospitals,
            }
        ),
        201,
    )
