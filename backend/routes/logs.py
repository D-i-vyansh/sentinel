from flask import Blueprint, jsonify
import json

logs_bp = Blueprint("logs", __name__)

@logs_bp.route("/logs", methods=["GET"])
def get_logs():
    try:
        with open("backend/logs/emotion_logs.json", "r") as f:
            lines = f.readlines()

        data = [json.loads(line) for line in lines[-20:]]  # SAFE
        return jsonify(data)

    except Exception as e:
        print("LOG ERROR:", e)
        return jsonify([])
    