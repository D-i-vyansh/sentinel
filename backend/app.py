from flask_cors import CORS
from backend.routes.predict import predict_bp
from backend.routes.logs import logs_bp
from backend.routes.attendance import attendance_bp
import os
from flask import Flask, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "../frontend"),
    static_folder=os.path.join(BASE_DIR, "../frontend"),
    static_url_path=""
)
CORS(app) 

# register routes
app.register_blueprint(attendance_bp)
app.register_blueprint(predict_bp)
app.register_blueprint(logs_bp)



@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)