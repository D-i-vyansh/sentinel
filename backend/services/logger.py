import json

def save_log(emotion, confidence):
    log = {
        "emotion": emotion,
        "confidence": confidence
    }

    with open("backend/logs/emotion_logs.json", "a") as f:
        f.write(json.dumps(log) + "\n")