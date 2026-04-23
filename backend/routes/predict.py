import time
from flask import Blueprint, request, jsonify
import numpy as np
import cv2
from backend.services.model_service import predict_emotion
from backend.services.face_service import recognize_face
from backend.services.attendance_service import mark_attendance
from backend.services.logger import save_log

predict_bp = Blueprint("predict", __name__)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# --- Persistent State Management ---
last_process_time = 0
current_person = "Unknown"
current_confidence = 0.0
current_emotion = "searching..."
log_counter = 0 
session_emotions = []  # Stores emotions for the session
is_processing = False
system_paused = False  # Locks system after attendance is marked

@predict_bp.route("/reset_attendance", methods=["POST"])
def reset_attendance():
    """Unlocks the system for the next student session"""
    global log_counter, session_emotions, system_paused, current_person, current_confidence, current_emotion
    log_counter = 0
    session_emotions = []
    current_person = "Unknown"
    current_confidence = 0.0
    current_emotion = "searching..."
    system_paused = False
    return jsonify({"status": "ready", "message": "System reset for next student"})

@predict_bp.route("/predict", methods=["POST"])
def predict():
    global last_process_time, current_person, is_processing, log_counter, session_emotions, system_paused, current_confidence, current_emotion
    
    # If system is waiting for "OK" button, send back the final state
    if system_paused:
        return jsonify({
            "status": "paused", 
            "person": current_person,
            "emotion": current_emotion,
            "confidence": current_confidence,
            "message": "Session locked. Click OK."
        })

    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    
    if img is None:
        return jsonify({"error": "Invalid image"}), 400

    # Basic face detection (Haar Cascade)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    if len(faces) > 0:
        (x, y, w, h) = faces[0]
        face_img = img[y:y+h, x:x+w]
        now = time.time()

        # Run AI logic every 5 seconds to prevent CPU overload
        if (now - last_process_time > 5) and not is_processing:
            is_processing = True
            try:
                # 1. Update Persistent State
                new_emotion, new_conf = predict_emotion(face_img)
                current_emotion = new_emotion
                current_confidence = float(new_conf)
                current_person = recognize_face(face_img)
                
                # 2. Log and Track
                save_log(current_person, current_emotion, current_confidence)
                session_emotions.append(current_emotion)
                log_counter += 1
                last_process_time = now

                # 3. Handle Completion (After 5 successful logs)
                if log_counter >= 5:
                    most_common = max(set(session_emotions), key=session_emotions.count)
                    # Calculation for focus score string
                    percentage_val = (session_emotions.count(most_common) / 5) * 100
                    percentage_str = f"{round(percentage_val, 1)}%"

                    if current_person != "Unknown":
                        mark_attendance(current_person, most_common, percentage_str)
                    
                    system_paused = True 
                    
                    return jsonify({
                        "status": "complete",
                        "person": current_person,
                        "dominant_emotion": most_common,
                        "emotion": most_common,
                        "confidence": current_confidence,
                        "percentage": percentage_str,
                        "message": "Attendance Recorded!"
                    })

            finally:
                is_processing = False

    # Always return the current state so the UI stays filled
    return jsonify({
        "person": current_person,
        "emotion": current_emotion,
        "confidence": current_confidence,
        "progress": f"{log_counter}/5",
        "status": "running"
    })