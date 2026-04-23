import csv
import os
from datetime import datetime, timedelta

ATTENDANCE_FILE = "backend/data/attendance.csv"


def mark_attendance(person_name, final_emotion="N/A", focus_score="0%"):
    """Core logic updated to store emotion and focus percentage"""
    if person_name == "Unknown":
        return False

    now = datetime.now()
    os.makedirs("backend/data", exist_ok=True)
    file_exists = os.path.isfile(ATTENDANCE_FILE)

    # 5-minute cooldown check
    if file_exists:
        with open(ATTENDANCE_FILE, "r") as f:
            reader = list(csv.DictReader(f))
            for row in reversed(reader[-10:]): 
                if row.get("Name") == person_name:
                    last_time = datetime.strptime(f"{row['Date']} {row['Time']}", "%Y-%m-%d %H:%M:%S")
                    if now - last_time < timedelta(minutes=1):
                        return False 

    # Write to CSV with extra columns
    with open(ATTENDANCE_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["Name", "Time", "Date", "Emotion", "Focus_Score"])
            
            writer.writerow([
                person_name, 
                now.strftime("%H:%M:%S"), 
                now.strftime("%Y-%m-%d"),
                final_emotion,
                focus_score
            ])
        
    return True
    
def handle_attendance(student_id, lecture_id):
    """
    This is the wrapper function required by routes/attendance.py
    It bridges the old 'student_id' logic with the new 'person_name' logic.
    """
    success = mark_attendance(student_id) # Using student_id as the name here

    if success:
        return {"status": "success", "message": f"Attendance marked for {student_id}"}
    else:
        return {"status": "duplicate", "message": "Already marked recently or Unknown user"}