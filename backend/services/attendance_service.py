from backend.database.db import mark_attendance

def handle_attendance(student_id, lecture_id):
    success = mark_attendance(student_id, lecture_id)

    if success:
        return {
            "status": "success",
            "message": "Attendance marked"
        }
    else:
        return {
            "status": "duplicate",
            "message": "Already marked for this lecture"
        }