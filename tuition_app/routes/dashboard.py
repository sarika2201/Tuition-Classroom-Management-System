"""
routes/dashboard.py - Dashboard with summary statistics
"""

from flask import Blueprint, render_template, session
from database import get_db
from routes.auth import login_required

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()

    # Total students
    total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]

    # Total courses
    total_courses = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]

    # Fee collection summary
    total_collected = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM fee_payments"
    ).fetchone()[0]

    # Total fees expected (sum of course fees for each student)
    total_expected = conn.execute("""
        SELECT COALESCE(SUM(c.fees), 0)
        FROM students s
        JOIN courses c ON s.course_id = c.id
    """).fetchone()[0]

    total_pending = max(0, total_expected - total_collected)

    # Recent payments (last 5)
    recent_payments = conn.execute("""
        SELECT fp.*, s.name as student_name, c.name as course_name
        FROM fee_payments fp
        JOIN students s ON fp.student_id = s.id
        LEFT JOIN courses c ON s.course_id = c.id
        ORDER BY fp.created_at DESC LIMIT 5
    """).fetchall()

    # Defaulters: students who paid less than course fee
    defaulters = conn.execute("""
        SELECT s.id, s.name, c.name as course_name, c.fees,
               COALESCE(SUM(fp.amount), 0) as paid,
               (c.fees - COALESCE(SUM(fp.amount), 0)) as pending
        FROM students s
        JOIN courses c ON s.course_id = c.id
        LEFT JOIN fee_payments fp ON fp.student_id = s.id
        GROUP BY s.id
        HAVING pending > 0
        ORDER BY pending DESC
        LIMIT 5
    """).fetchall()

    # Today's attendance
    today_present = conn.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE date = DATE('now') AND status = 'Present'
    """).fetchone()[0]

    # Course-wise student count
    course_stats = conn.execute("""
        SELECT c.name, COUNT(s.id) as count
        FROM courses c
        LEFT JOIN students s ON s.course_id = c.id
        GROUP BY c.id
    """).fetchall()

    conn.close()

    return render_template('dashboard.html',
        total_students=total_students,
        total_courses=total_courses,
        total_collected=total_collected,
        total_pending=total_pending,
        total_expected=total_expected,
        recent_payments=recent_payments,
        defaulters=defaulters,
        today_present=today_present,
        course_stats=course_stats
    )
