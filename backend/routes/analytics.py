from flask import Blueprint, jsonify, request
import pandas as pd
from datetime import datetime, timedelta

analytics_bp = Blueprint("analytics", __name__)
CSV_PATH = "backend/data/attendance.csv" # Ensure this matches your path

def load_data():
    try:
        df = pd.read_csv(CSV_PATH)
        df['Date'] = pd.to_datetime(df['Date'])
        # Clean Focus Score (remove % and convert to float)
        df['Focus_Score'] = df['Focus_Score'].str.replace('%', '').astype(float)
        return df
    except Exception as e:
        return None

@analytics_bp.route("/api/wellbeing_data")
def wellbeing_data():
    df = load_data()
    if df is None: return jsonify([])
    
    # Group by date to get average focus/well-being per day
    daily_stats = df.groupby('Date')['Focus_Score'].mean().reset_index()
    daily_stats['Date'] = daily_stats['Date'].dt.strftime('%Y-%m-%d')
    
    return jsonify(daily_stats.to_dict(orient='records'))


@analytics_bp.route("/api/student_history")
def student_history():
    student_name = request.args.get('name')
    df = load_data() # Ensure your load_data() function is working
    
    if df is None or not student_name: 
        return jsonify([])

    # 1. Filter by name (case-insensitive)
    filtered_df = df[df['Name'].str.lower() == student_name.lower()].copy()
    
    if filtered_df.empty:
        return jsonify([])

    # 2. Sort by newest first
    # We convert Date and Time to a temporary datetime to sort accurately
    filtered_df['SortTime'] = pd.to_datetime(filtered_df['Date'].astype(str) + ' ' + filtered_df['Time'].astype(str))
    results = filtered_df.sort_values(by='SortTime', ascending=False)
    
    # 3. Clean up the date for JSON
    results['Date'] = pd.to_datetime(results['Date']).dt.strftime('%Y-%m-%d')
    
    # REMOVED: .head() and one_week_ago filters
    return jsonify(results.drop(columns=['SortTime']).to_dict(orient='records'))