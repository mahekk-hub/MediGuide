"""
hospital_service.py
Recommends nearby hospitals from the static directory in data/hospitals.json,
ranked by specialist match (or ER availability first, for emergencies) and
then by distance.

Note: this is a simulated directory for the prototype — there is no live
geocoding/maps integration, so "nearby" is illustrative rather than based on
the user's real coordinates. See README for how a real maps API would slot
in here.
"""

import json
import os

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data"
)
HOSPITALS_PATH = os.path.join(DATA_DIR, "hospitals.json")

_cache = None


def _load_hospitals():
    global _cache
    if _cache is None:
        with open(HOSPITALS_PATH, "r", encoding="utf-8") as f:
            _cache = json.load(f)["hospitals"]
    return _cache


def recommend_hospitals(specialist, urgency_level="nonurgent", limit=4):
    hospitals = [dict(h) for h in _load_hospitals()]
    for h in hospitals:
        h["match"] = specialist in h["specialties"]

    if urgency_level == "emergency":
        hospitals.sort(key=lambda h: (not h["er"], h["distance_km"]))
    else:
        hospitals.sort(key=lambda h: (not h["match"], h["distance_km"]))

    return hospitals[:limit]
