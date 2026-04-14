import csv
import os
from datetime import datetime

FILE_PATH = "attendance.csv"

def init_db():
    if not os.path.exists(FILE_PATH):
        with open(FILE_PATH, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["student_id", "lecture_id", "date", "time"])

def mark_attendance(student_id, lecture_id):
    init_db()

    today = datetime.now().date()
    
    # check duplicate
    with open(FILE_PATH, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row["student_id"] == str(student_id) and
                row["lecture_id"] == lecture_id and
                row["date"] == str(today)):
                return False  # already marked

    # add new entry
    with open(FILE_PATH, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            student_id,
            lecture_id,
            today,
            datetime.now().time()
        ])

    return True