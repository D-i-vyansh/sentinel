from flask import Blueprint, request, jsonify
from backend.services.logger import save_log
import numpy as np
import cv2
from backend.services.model_service import predict_emotion


predict_bp = Blueprint("predict", __name__)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

@predict_bp.route("/predict", methods=["POST"])
def predict():
    file = request.files["image"]

    img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    if len(faces) > 0:
        (x, y, w, h) = faces[0]
        img = img[y:y+h, x:x+w]

    emotion, confidence = predict_emotion(img)
    save_log(emotion, confidence)

    return jsonify({
        "emotion": emotion,
        "confidence": confidence
    })
# Load the face detector once at the top





    