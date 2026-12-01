"""
disease_service.py
Predicts the most likely diseases for a given symptom list.

Primary path: the trained scikit-learn model in ml/ (see ml/train.py).
Fallback path: simple weighted symptom-overlap scoring against
data/diseases.json, used automatically if the model hasn't been trained
yet or fails to load, so the app degrades gracefully instead of breaking.
"""

import os
import sys

from backend.models.disease_model import get_diseases

ML_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ml")
if ML_DIR not in sys.path:
    sys.path.insert(0, ML_DIR)


def _rule_based_predict(symptoms, top_n=4):
    """Mirrors the original prototype's overlap-scoring formula as a dependable fallback."""
    normalized = set(s.lower().strip() for s in symptoms)
    scored = []
    for d in get_diseases():
        matched = [s for s in d.symptoms if s in normalized]
        if not matched:
            continue
        confidence = round(
            (len(matched) / len(d.symptoms)) * 60 + (len(matched) / max(len(normalized), 1)) * 40
        )
        scored.append({"disease": d.name, "confidence": confidence})
    scored.sort(key=lambda x: x["confidence"], reverse=True)
    return scored[:top_n]


def predict_diseases(symptoms, top_n=4):
    """
    Returns a ranked list of {"disease": str, "confidence": int}.
    Always returns at least one entry (falls back to a generic "no strong
    match" result, mirroring the original prototype's behaviour).
    """
    results = []
    try:
        from predict import predict_diseases as ml_predict

        results = ml_predict(symptoms, top_n=top_n)
    except Exception:
        results = []

    if not results:
        results = _rule_based_predict(symptoms, top_n=top_n)

    if not results:
        results = [{"disease": "No strong match found", "confidence": 0}]

    return results
