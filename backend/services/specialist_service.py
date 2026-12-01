"""
specialist_service.py
Maps a predicted disease (or ranked list of predictions) to the
recommended medical specialist, using the disease -> specialist
mapping in data/diseases.json.
"""

from backend.models.disease_model import get_disease_by_name

DEFAULT_SPECIALIST = "General Physician"


def recommend_specialist(predictions):
    """
    predictions: ranked list of {"disease": str, "confidence": int} (output of
    disease_service.predict_diseases). Returns the specialist name for the
    top-ranked disease, defaulting to General Physician if unknown.
    """
    if not predictions:
        return DEFAULT_SPECIALIST

    top_disease = get_disease_by_name(predictions[0]["disease"])
    return top_disease.specialist if top_disease else DEFAULT_SPECIALIST
