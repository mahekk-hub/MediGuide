"""
tests/test_api.py
End-to-end API tests: register -> login -> check symptoms -> history,
run against a temporary SQLite database so they never touch
backend/database/app.db.

Run from the project root:
    python -m unittest discover -s tests
"""

import os
import sys
import tempfile
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml"))

# Point the database module at a temp file BEFORE importing anything that uses it.
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["APP_DB_PATH"] = _tmp_db.name

from backend.database.database import init_db
from backend.main import create_app


class TestSymptomCheckerAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.app = create_app()
        cls.client = cls.app.test_client()

    @classmethod
    def tearDownClass(cls):
        try:
            os.remove(_tmp_db.name)
        except OSError:
            pass

    def _register(self, email="patient@example.com", role="patient"):
        return self.client.post(
            "/api/auth/register",
            json={"name": "Test User", "email": email, "password": "secret123", "role": role},
        )

    def test_health_check(self):
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["status"], "ok")

    def test_register_and_login(self):
        r = self._register(email="reg_login@example.com")
        self.assertEqual(r.status_code, 201)
        self.assertIn("token", r.get_json())

        r = self.client.post(
            "/api/auth/login",
            json={"email": "reg_login@example.com", "password": "secret123"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn("token", r.get_json())

    def test_duplicate_email_rejected(self):
        self._register(email="dupe@example.com")
        r = self._register(email="dupe@example.com")
        self.assertEqual(r.status_code, 409)

    def test_invalid_role_rejected(self):
        r = self.client.post(
            "/api/auth/register",
            json={"name": "X", "email": "badrole@example.com", "password": "secret123", "role": "wizard"},
        )
        self.assertEqual(r.status_code, 400)

    def test_symptom_check_requires_auth(self):
        r = self.client.post("/api/symptoms/check", json={"symptoms": ["fever"]})
        self.assertEqual(r.status_code, 401)

    def test_full_symptom_check_and_history_flow(self):
        reg = self._register(email="flow@example.com")
        token = reg.get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        r = self.client.post(
            "/api/symptoms/check",
            json={"symptoms": ["sneezing", "runny nose", "itchy eyes"], "location": "Chennai"},
            headers=headers,
        )
        self.assertEqual(r.status_code, 201)
        body = r.get_json()
        self.assertIn("check_id", body)
        self.assertIn("predictions", body)
        self.assertIn("urgency", body)
        self.assertIn("hospitals", body)

        r = self.client.get("/api/history", headers=headers)
        self.assertEqual(r.status_code, 200)
        history = r.get_json()["history"]
        self.assertGreaterEqual(len(history), 1)

        check_id = history[0]["id"]
        r = self.client.get(f"/api/history/{check_id}", headers=headers)
        self.assertEqual(r.status_code, 200)
        self.assertIn("predictions", r.get_json())

    def test_history_is_scoped_per_user(self):
        reg_a = self._register(email="user_a@example.com")
        token_a = reg_a.get_json()["token"]
        reg_b = self._register(email="user_b@example.com")
        token_b = reg_b.get_json()["token"]

        self.client.post(
            "/api/symptoms/check",
            json={"symptoms": ["fever", "cough"]},
            headers={"Authorization": f"Bearer {token_a}"},
        )

        r = self.client.get("/api/history", headers={"Authorization": f"Bearer {token_b}"})
        self.assertEqual(r.get_json()["history"], [])


if __name__ == "__main__":
    unittest.main()
