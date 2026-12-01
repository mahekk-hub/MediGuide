"""routes/hospitals.py — stateless nearby-hospitals endpoint."""

from flask import Blueprint, jsonify, request

from backend.services.hospital_service import recommend_hospitals

hospitals_bp = Blueprint("hospitals", __name__, url_prefix="/api/hospitals")


@hospitals_bp.route("", methods=["GET"])
def hospitals():
    specialist = request.args.get("specialist", "General Physician")
    urgency_level = request.args.get("urgency_level", "nonurgent")
    return jsonify({"hospitals": recommend_hospitals(specialist, urgency_level)}), 200
