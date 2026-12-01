"""
tests/test_prediction.py
Unit tests for backend.services.disease_service.predict_diseases().

Run from the project root:
    python -m unittest discover -s tests
"""

import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml"))

from backend.services.disease_service import predict_diseases


class TestDiseasePrediction(unittest.TestCase):
    def test_cardiac_symptoms_rank_angina_or_hypertension_first(self):
        results = predict_diseases(["chest pain", "shortness of breath", "sweating"])
        self.assertTrue(len(results) > 0)
        top_names = {r["disease"] for r in results[:2]}
        self.assertTrue(
            top_names & {"Angina / Cardiac Chest Pain", "Hypertensive Crisis"},
            f"Expected a cardiac condition near the top, got {results}",
        )

    def test_allergy_symptoms_rank_allergic_rhinitis_first(self):
        results = predict_diseases(["sneezing", "runny nose", "itchy eyes"])
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0]["disease"], "Allergic Rhinitis")

    def test_confidence_scores_are_valid_percentages(self):
        results = predict_diseases(["fever", "cough", "fatigue"])
        for r in results:
            self.assertGreaterEqual(r["confidence"], 0)
            self.assertLessEqual(r["confidence"], 100)

    def test_results_sorted_descending_by_confidence(self):
        results = predict_diseases(["headache", "nausea", "light sensitivity"])
        confidences = [r["confidence"] for r in results]
        self.assertEqual(confidences, sorted(confidences, reverse=True))

    def test_unknown_symptoms_still_return_a_fallback_result(self):
        results = predict_diseases(["unobtanium toe", "made up symptom"])
        self.assertGreaterEqual(len(results), 1)

    def test_respects_top_n_limit(self):
        results = predict_diseases(["fever", "cough", "fatigue", "body ache"], top_n=2)
        self.assertLessEqual(len(results), 2)


if __name__ == "__main__":
    unittest.main()
