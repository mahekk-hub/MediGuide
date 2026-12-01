"""
disease_model.py
Lightweight data model + loader for the static disease knowledge base stored
in data/diseases.json. This is the shared "domain object" used by the
prediction, specialist and urgency services.
"""

import json
import os
from dataclasses import dataclass, field
from typing import List

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data"
)
DISEASES_PATH = os.path.join(DATA_DIR, "diseases.json")


@dataclass
class Disease:
    name: str
    specialist: str
    symptoms: List[str]
    severity: int
    description: str = ""


_cache = {"diseases": None, "red_flags": None}


def load_knowledge_base():
    """Load (and cache) the disease list + red-flag symptom list."""
    if _cache["diseases"] is None:
        with open(DISEASES_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
        _cache["diseases"] = [Disease(**d) for d in raw["diseases"]]
        _cache["red_flags"] = set(raw.get("red_flag_symptoms", []))
    return _cache["diseases"], _cache["red_flags"]


def get_diseases() -> List[Disease]:
    diseases, _ = load_knowledge_base()
    return diseases


def get_red_flags():
    _, red_flags = load_knowledge_base()
    return red_flags


def get_disease_by_name(name: str):
    for d in get_diseases():
        if d.name == name:
            return d
    return None


def all_symptom_vocabulary() -> List[str]:
    """Union of every symptom mentioned across all diseases, sorted for determinism."""
    vocab = set()
    for d in get_diseases():
        vocab.update(d.symptoms)
    return sorted(vocab)
