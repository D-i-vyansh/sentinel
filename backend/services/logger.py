import json
from datetime import datetime

def save_log(person, emotion, confidence):
    log = {
        "person": person,
        "emotion": emotion,
        "confidence": round(float(confidence), 2),
        "time": datetime.now().strftime("%H:%M:%S")
    }
    with open("backend/logs/emotion_logs.json", "a") as f:
        f.write(json.dumps(log) + "\n")