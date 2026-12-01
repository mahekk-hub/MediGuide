"""
predict.py
Loads the trained model (ml/saved_models/disease_model.pkl) once and exposes
predict_diseases(symptoms) for the backend's disease_service to call.

Raises FileNotFoundError if the model hasn't been trained yet (run
`python ml/train.py` first) — the backend service catches this and falls
back to rule-based matching so the app still works out of the box.
"""

import os

import joblib

from preprocessing import vectorize

ML_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(ML_DIR, "saved_models", "disease_model.pkl")

_bundle = None


def _load():
    global _bundle
    if _bundle is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"No trained model at {MODEL_PATH}. Run `python ml/train.py` first."
            )
        _bundle = joblib.load(MODEL_PATH)
    return _bundle


def predict_diseases(symptoms, top_n=4):
    """
    symptoms: list[str]
    returns: list[{"disease": str, "confidence": int}] sorted by confidence desc,
             confidence is a 0-100 percentage, length <= top_n.
    """
    bundle = _load()
    model, vocab = bundle["model"], bundle["vocab"]

    vector = vectorize(symptoms, vocab)
    if sum(vector) == 0:
        return []

    import pandas as pd  # local import keeps module import-time light

    row = pd.DataFrame([vector], columns=vocab)
    probs = model.predict_proba(row)[0]
    ranked = sorted(zip(model.classes_, probs), key=lambda x: x[1], reverse=True)

    results = [
        {"disease": disease, "confidence": round(prob * 100)}
        for disease, prob in ranked[:top_n]
        if prob > 0
    ]
    return results


if __name__ == "__main__":
    import sys

    test_symptoms = sys.argv[1:] or ["chest pain", "shortness of breath", "sweating"]
    print(f"Symptoms: {test_symptoms}")
    for r in predict_diseases(test_symptoms):
        print(f"  {r['disease']:<35} {r['confidence']}%")
