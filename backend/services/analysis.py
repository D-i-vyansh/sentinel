def check_alert(logs):
    recent = [log["emotion"] for log in logs[-10:]]

    sad_count = recent.count("sad")

    if sad_count >= 6:
        return "⚠ High Stress Detected"

    return "Normal"