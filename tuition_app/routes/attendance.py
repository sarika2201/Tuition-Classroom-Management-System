"""
routes/attendance.py - Attendance marking and history
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db
from routes.auth import login_required
from datetime import datetime, date

attendance_bp = Blueprint('attendance', __name__)

@attendance_bp.route('/attendance')
@login_required
def attendance():
    conn = get_db()
    selected_date = request.args.get('date', date.today().strftime('%Y-%m-%d'))
    course_filter = request.args.get('course_id', '')

    # Students with their attendance for selected date
    query = """
        SELECT s.id, s.name, c.name as course_name, c.id as course_id,
               a.status
        FROM students s
        LEFT JOIN courses c ON s.course_id = c.id
        LEFT JOIN attendance a ON a.student_id = s.id AND a.date = ?
        WHERE 1=1
    """
    params = [selected_date]

    if course_filter:
        query += " AND s.course_id = ?"
        params.append(course_filter)

    query += " ORDER BY c.name, s.name"
    students = conn.execute(query, params).fetchall()

    # Attendance history (last 10 days)
    history = conn.execute("""
        SELECT a.date, 
               COUNT(CASE WHEN a.status='Present' THEN 1 END) as present_count,
               COUNT(CASE WHEN a.status='Absent' THEN 1 END) as absent_count
        FROM attendance a
        GROUP BY a.date
        ORDER BY a.date DESC LIMIT 10
    """).fetchall()

    courses = conn.execute("SELECT * FROM courses ORDER BY name").fetchall()

    present_today = sum(1 for s in students if s['status'] == 'Present')
    absent_today = sum(1 for s in students if s['status'] == 'Absent')
    not_marked = sum(1 for s in students if s['status'] is None)

    conn.close()
    return render_template('attendance.html',
        students=students,
        selected_date=selected_date,
        courses=courses,
        course_filter=course_filter,
        history=history,
        present_today=present_today,
        absent_today=absent_today,
        not_marked=not_marked
    )

@attendance_bp.route('/attendance/mark', methods=['POST'])
@login_required
def mark_attendance():
    att_date = request.form.get('date', date.today().strftime('%Y-%m-%d'))
    student_ids = request.form.getlist('student_ids')
    course_filter = request.form.get('course_filter', '')

    conn = get_db()

    # Get all students for this date (to know who wasn't checked = Absent)
    query = "SELECT id FROM students WHERE 1=1"
    params = []
    if course_filter:
        query += " AND course_id = ?"
        params.append(course_filter)
    all_students = conn.execute(query, params).fetchall()

    for student in all_students:
        sid = str(student['id'])
        status = 'Present' if sid in student_ids else 'Absent'
        conn.execute("""
            INSERT INTO attendance (student_id, date, status)
            VALUES (?, ?, ?)
            ON CONFLICT(student_id, date) DO UPDATE SET status = excluded.status
        """, (sid, att_date, status))

    conn.commit()
    conn.close()

    flash(f'Attendance marked for {att_date}: {len(student_ids)} present.', 'success')
    return redirect(url_for('attendance.attendance', date=att_date, course_id=course_filter))

@attendance_bp.route('/attendance/history/<int:student_id>')
@login_required
def student_attendance_history(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    records = conn.execute("""
        SELECT * FROM attendance WHERE student_id = ?
        ORDER BY date DESC
    """, (student_id,)).fetchall()
    present = sum(1 for r in records if r['status'] == 'Present')
    total = len(records)
    conn.close()
    return render_template('attendance_history.html',
        student=student, records=records,
        present=present, total=total
    )
