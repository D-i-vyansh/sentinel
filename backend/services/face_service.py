from deepface import DeepFace
import pandas as pd
import os

DB_PATH = "backend/database/faces"

def recognize_face(face_img):
    try:
        # Check if database directory exists and has files
        if not os.path.exists(DB_PATH) or not any(os.scandir(DB_PATH)):
            return "Unknown"

        # find identity using VGG-Face (default, very reliable)
        # enforce_detection=False because we already cropped the face in the route
        results = DeepFace.find(
            img_path=face_img,
            db_path=DB_PATH,
            model_name="VGG-Face",
            distance_metric="cosine",
            enforce_detection=False,
            silent=True
        )

        if len(results) > 0 and not results[0].empty:
            # Get the path of the best match
            identity_path = results[0].iloc[0]['identity']
            # Extract folder name: "backend/database/faces/Divyansh/img.jpg" -> "Divyansh"
            person_name = os.path.basename(os.path.dirname(identity_path))
            return person_name
        
        return "Unknown"

    except Exception as e:
        print(f"Recognition Error: {e}")
        return "Unknown"