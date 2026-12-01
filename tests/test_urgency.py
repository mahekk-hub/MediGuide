"""
tests/test_urgency.py
Unit tests for backend.services.urgency_service.classify_urgency().

Run from the project root:
    python -m unittest discover -s tests
"""

import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml"))

from backend.services.urgency_service import classify_urgency


class TestUrgencyClassification(unittest.TestCase):
    def test_red_flag_symptom_always_triggers_emergency(self):
        result = classify_urgency(["chest pain", "mild headache"], predictions=[])
        self.assertEqual(result["level"], "emergency")

    def test_stroke_warning_signs_are_emergency(self):
        result = classify_urgency(
            ["sudden weakness", "slurred speech", "facial drooping"], predictions=[]
        )
        self.assertEqual(result["level"], "emergency")

    def test_high_severity_top_disease_is_urgent(self):
        predictions = [{"disease": "Asthma Exacerbation", "confidence": 80}]
        result = classify_urgency(["wheezing", "chest tightness"], predictions)
        self.assertEqual(result["level"], "urgent")

    def test_mild_disease_single_symptom_is_nonurgent(self):
        predictions = [{"disease": "Tension Headache", "confidence": 70}]
        result = classify_urgency(["headache"], predictions)
        self.assertEqual(result["level"], "nonurgent")

    def test_moderate_severity_with_many_symptoms_is_urgent(self):
        predictions = [{"disease": "Gastroenteritis", "confidence": 60}]
        result = classify_urgency(
            ["nausea", "vomiting", "diarrhea", "abdominal pain"], predictions
        )
        self.assertEqual(result["level"], "urgent")

    def test_result_always_has_title_and_text(self):
        result = classify_urgency(["rash", "itching"], predictions=[])
        self.assertIn("title", result)
        self.assertIn("text", result)
        self.assertTrue(result["title"])
        self.assertTrue(result["text"])


if __name__ == "__main__":
    unittest.main()
