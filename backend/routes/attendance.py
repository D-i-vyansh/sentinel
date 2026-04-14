from flask import Blueprint, request, jsonify
from backend.services.attendance_service import handle_attendance

attendance_bp = Blueprint("attendance", __name__)

@attendance_bp.route("/mark_attendance", methods=["POST"])
def mark_attendance_route():
    data = request.json

    student_id = data.get("student_id")
    lecture_id = data.get("lecture_id")

    if not student_id or not lecture_id:
        return jsonify({"error": "Missing data"}), 400

    result = handle_attendance(student_id, lecture_id)

    return jsonify(result)