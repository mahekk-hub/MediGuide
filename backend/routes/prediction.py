"""routes/prediction.py — stateless disease-prediction endpoint."""

from flask import Blueprint, jsonify, request

from backend.services.disease_service import predict_diseases

prediction_bp = Blueprint("prediction", __name__, url_prefix="/api/predict")


@prediction_bp.route("", methods=["POST"])
def predict():
    body = request.get_json(silent=True) or {}
    symptoms = body.get("symptoms") or []
    if not isinstance(symptoms, list) or not symptoms:
        return jsonify({"error": "symptoms must be a non-empty list of strings"}), 400

    predictions = predict_diseases(symptoms)
    return jsonify({"predictions": predictions}), 200
