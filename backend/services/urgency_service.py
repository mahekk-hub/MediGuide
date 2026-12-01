"""
urgency_service.py
Classifies how urgently a user should seek care: emergency / urgent / nonurgent.

Logic (mirrors the original prototype, now server-side and testable):
  - Any red-flag symptom present -> emergency, regardless of anything else.
  - Otherwise, use the top predicted disease's severity plus how many
    symptoms were reported to decide between urgent and nonurgent.
"""

from backend.models.disease_model import get_disease_by_name, get_red_flags

URGENCY_COPY = {
    "emergency": {
        "title": "Emergency — seek care immediately",
        "text": (
            "One or more symptoms you entered can indicate a serious condition. "
            "Go to the nearest emergency department or call your local emergency number now."
        ),
    },
    "urgent": {
        "title": "Urgent — see a doctor soon",
        "text": (
            "Your symptoms suggest something that should be checked within the next "
            "24–48 hours, not necessarily an emergency."
        ),
    },
    "nonurgent": {
        "title": "Non-urgent — routine care",
        "text": "Your symptoms look mild. Monitor them and book a routine appointment if they persist or worsen.",
    },
}


def classify_urgency(symptoms, predictions):
    """
    symptoms:    list[str] as entered by the user
    predictions: ranked list of {"disease": str, "confidence": int}
    returns: {"level": "emergency"|"urgent"|"nonurgent", "title": str, "text": str}
    """
    normalized = set(s.lower().strip() for s in symptoms)
    red_flags = get_red_flags()

    if normalized & red_flags:
        level = "emergency"
    else:
        top_severity = 1
        if predictions:
            top_disease = get_disease_by_name(predictions[0]["disease"])
            if top_disease:
                top_severity = top_disease.severity

        if top_severity >= 4:
            level = "urgent"
        elif top_severity >= 2 and len(normalized) >= 3:
            level = "urgent"
        else:
            level = "nonurgent"

    copy = URGENCY_COPY[level]
    return {"level": level, "title": copy["title"], "text": copy["text"]}
