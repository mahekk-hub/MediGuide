"""
main.py
AI Symptom Checker — Flask backend entry point.

Run:
    cd backend
    python main.py
Serves the API on http://localhost:5000 and creates database/app.db on
first run (see database/schema.sql for the table definitions).
"""

import os
import sys

from flask import Flask, jsonify

# Allow `backend.xxx` absolute imports whether this is run as a script
# (python main.py) or as a module (python -m backend.main).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database.database import init_db
from backend.routes.auth import auth_bp
from backend.routes.history import history_bp
from backend.routes.hospitals import hospitals_bp
from backend.routes.prediction import prediction_bp
from backend.routes.specialist import specialist_bp
from backend.routes.symptoms import symptoms_bp
from backend.routes.urgency import urgency_bp


def create_app():
    app = Flask(__name__)

    app.register_blueprint(auth_bp)
    app.register_blueprint(symptoms_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(specialist_bp)
    app.register_blueprint(urgency_bp)
    app.register_blueprint(hospitals_bp)
    app.register_blueprint(history_bp)

    # Minimal manual CORS so the static frontend (opened from a different
    # origin/port) can call this API during local development.
    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        return response

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    @app.errorhandler(404)
    def not_found(_e):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def server_error(_e):
        return jsonify({"error": "Internal server error"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
