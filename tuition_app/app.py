"""
Tuition Class Management System
Main Flask application entry point
"""

from flask import Flask
from database import init_db
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.students import students_bp
from routes.courses import courses_bp
from routes.fees import fees_bp
from routes.attendance import attendance_bp
import os

app = Flask(__name__)
app.secret_key = 'tuition_secret_key_2024_change_in_production'

# Register blueprints (modular routes)
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(students_bp)
app.register_blueprint(courses_bp)
app.register_blueprint(fees_bp)
app.register_blueprint(attendance_bp)

if __name__ == '__main__':
    # Initialize database on first run
    init_db()
    print("✅ Database initialized")
    print("🚀 Starting Tuition Management System...")
    print("📌 Open http://127.0.0.1:5000 in your browser")
    print("🔑 Default login: admin / admin123")
    app.run(debug=True)
