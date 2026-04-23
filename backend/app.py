import os
import pandas as pd
from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS


# Import your existing blueprints
from backend.routes.predict import predict_bp
from backend.routes.logs import logs_bp
from backend.routes.attendance import attendance_bp
from backend.routes.analytics import analytics_bp 

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '5'

# Current directory is /backend
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    # Adjusted to point to the frontend folder correctly
    template_folder=os.path.join(BASE_DIR, "../frontend"),
    static_folder=os.path.join(BASE_DIR, "../frontend"),
    static_url_path=""
)
CORS(app) 

# Register routes
app.register_blueprint(attendance_bp)
app.register_blueprint(predict_bp)
app.register_blueprint(logs_bp)
app.register_blueprint(analytics_bp) 

# --- CRITICAL PATHS ---
# Ensure these folders exist: backend/database/faces and backend/data
STUDENT_IMG_DIR = os.path.abspath(os.path.join(BASE_DIR, "database/faces/"))
print(STUDENT_IMG_DIR)
ATTENDANCE_CSV = os.path.join(BASE_DIR, "data/attendance.csv")

# --- PAGE ROUTES ---

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/directory")
def directory_page():
    # Serves the student directory HTML
    return render_template("directory.html")

@app.route("/history")
def history_page():
    # Serves the history analytics HTML
    return render_template("history.html")
@app.route("/alerts")
def alert_page():
    # Serves the history analytics HTML
    return render_template("alerts.html")

# --- API ENDPOINTS ---


    
print(f"🔍 SCANNING IMAGES AT: {STUDENT_IMG_DIR}", flush=True)

@app.route('/api/get_all_students')
def get_all_students():
    try:
        # Scan for folders in backend/database/faces
        items = os.listdir(STUDENT_IMG_DIR)
        students = []
        
        for item in items:
            item_path = os.path.join(STUDENT_IMG_DIR, item)
            
            if os.path.isdir(item_path):
                # Find the first image file inside the folder (e.g., divyansh/photo.jpg)
                folder_contents = os.listdir(item_path)
                # Look for common image extensions
                image_name = next((f for f in folder_contents if f.lower().endswith(('.png', '.jpg', '.jpeg'))), None)
                
                students.append({
                    "name": item.upper(), # Matches the uppercase style in your screenshot
                    "image_file": f"{item}/{image_name}" if image_name else None # Path relative to STUDENT_IMG_DIR
                })
        return jsonify(students)
    except Exception as e:
        print(f"Directory Error: {e}", flush=True)
        return jsonify([])
    except Exception as e:
        print(f"🔥 Error scanning folders: {e}", flush=True)
        return jsonify([])
@app.route('/api/historical_alerts')
def historical_alerts():
    if not os.path.exists(ATTENDANCE_CSV):
        return jsonify([])

    try:
        df = pd.read_csv(ATTENDANCE_CSV)
        if df.empty:
            return jsonify([])

        # 1. Define what we consider "Negative"
        neg_emotions = ['sad', 'angry', 'fear', 'disgust', 'contempt']
        
        # 2. Group by Name and calculate stats
        # Create a boolean column for negative mood
        df['is_negative'] = df['Emotion'].str.lower().isin(neg_emotions)
        
        # Grouping
        stats = df.groupby('Name').agg(
            total_entries=('Emotion', 'count'),
            negative_entries=('is_negative', 'sum')
        ).reset_index()

        # 3. Calculate Ratio
        stats['stress_ratio'] = stats['negative_entries'] / stats['total_entries']

        # 4. Filter by your 75% threshold
        threshold = 0.75
        high_risk_students = stats[stats['stress_ratio'] >= threshold].copy()

        # 5. Format for Frontend
        alerts = []
        for _, row in high_risk_students.iterrows():
            alerts.append({
                "name": row['Name'].upper(),
                "ratio": round(row['stress_ratio'] * 100, 1),
                "total": int(row['total_entries']),
                "neg_count": int(row['negative_entries']),
                "severity": "HIGH" if row['stress_ratio'] > 0.85 else "MEDIUM"
            })

        return jsonify(alerts)

    except Exception as e:
        print(f"Alert Logic Error: {e}")
        return jsonify([])

@app.route('/student_photos/<path:filename>')
def serve_student_photo(filename):
    # This serves files from backend/database/faces
    return send_from_directory(STUDENT_IMG_DIR, filename)
# //.........
@app.route('/api/dashboard_stats')
def get_dashboard_stats():
    if not os.path.exists(ATTENDANCE_CSV):
        return jsonify({"wellbeing": 0, "focus": 0, "anxiety": 0, "fatigue": 0})

    try:
        df = pd.read_csv(ATTENDANCE_CSV)
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Filter for last 7 days
        last_week = datetime.now() - timedelta(days=7)
        week_df = df[df['Date'] >= last_week]
        
        if week_df.empty:
            return jsonify({"wellbeing": 0, "focus": 0, "anxiety": 0, "fatigue": 0})

        # 1. Calculate Wellbeing Score (Average of Focus_Score)
        # Strip '%' and convert to float
        focus_values = week_df['Focus_Score'].str.replace('%', '').astype(float)
        avg_focus = focus_values.mean()

        # 2. Calculate Anxiety (Based on 'sad', 'fear', 'angry' counts)
        anxiety_emotions = ['sad', 'fear', 'angry', 'disgust']
        anxiety_count = week_df['Emotion'].isin(anxiety_emotions).sum()
        anxiety_score = (anxiety_count / len(week_df)) * 100

        # 3. Calculate Fatigue (Based on 'neutral' and 'sad' trends)
        fatigue_emotions = ['neutral', 'sad', 'contempt']
        fatigue_count = week_df['Emotion'].isin(fatigue_emotions).sum()
        fatigue_score = (fatigue_count / len(week_df)) * 80 # Scaled for visual realism

        return jsonify({
            "wellbeing": round(avg_focus, 1),
            "focus": round(avg_focus, 1),
            "anxiety": round(anxiety_score, 1),
            "fatigue": round(fatigue_score, 1)
        })
    except Exception as e:
        print(f"Stats Error: {e}")
        return jsonify({"error": str(e)}), 500
    
# //..................
if __name__ == "__main__":
    # Ensure the image directory exists before starting
    if not os.path.exists(STUDENT_IMG_DIR):
        os.makedirs(STUDENT_IMG_DIR)
        print(f"Created missing directory: {STUDENT_IMG_DIR}")
        
    app.run(debug=True)

