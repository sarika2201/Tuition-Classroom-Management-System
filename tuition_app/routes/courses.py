"""
routes/courses.py - Course CRUD operations
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db
from routes.auth import login_required

courses_bp = Blueprint('courses', __name__)

@courses_bp.route('/courses')
@login_required
def courses():
    conn = get_db()
    courses_list = conn.execute("""
        SELECT c.*, COUNT(s.id) as student_count
        FROM courses c
        LEFT JOIN students s ON s.course_id = c.id
        GROUP BY c.id
        ORDER BY c.name
    """).fetchall()
    conn.close()
    return render_template('courses.html', courses=courses_list)

@courses_bp.route('/courses/add', methods=['GET', 'POST'])
@login_required
def add_course():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        duration = request.form.get('duration', '').strip()
        fees = request.form.get('fees', 0)
        description = request.form.get('description', '').strip()

        if not name or not duration:
            flash('Course name and duration are required.', 'error')
        else:
            try:
                fees = float(fees)
                conn = get_db()
                conn.execute(
                    "INSERT INTO courses (name, duration, fees, description) VALUES (?,?,?,?)",
                    (name, duration, fees, description)
                )
                conn.commit()
                conn.close()
                flash(f'Course "{name}" added successfully!', 'success')
                return redirect(url_for('courses.courses'))
            except ValueError:
                flash('Invalid fees amount.', 'error')

    return render_template('course_form.html', course=None)

@courses_bp.route('/courses/edit/<int:course_id>', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    conn = get_db()
    course = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()

    if not course:
        flash('Course not found.', 'error')
        conn.close()
        return redirect(url_for('courses.courses'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        duration = request.form.get('duration', '').strip()
        fees = request.form.get('fees', 0)
        description = request.form.get('description', '').strip()

        if not name:
            flash('Course name is required.', 'error')
        else:
            try:
                fees = float(fees)
                conn.execute(
                    "UPDATE courses SET name=?, duration=?, fees=?, description=? WHERE id=?",
                    (name, duration, fees, description, course_id)
                )
                conn.commit()
                flash(f'Course "{name}" updated!', 'success')
                conn.close()
                return redirect(url_for('courses.courses'))
            except ValueError:
                flash('Invalid fees amount.', 'error')

    conn.close()
    return render_template('course_form.html', course=course)

@courses_bp.route('/courses/delete/<int:course_id>', methods=['POST'])
@login_required
def delete_course(course_id):
    conn = get_db()
    # Check if students are enrolled
    count = conn.execute(
        "SELECT COUNT(*) FROM students WHERE course_id = ?", (course_id,)
    ).fetchone()[0]

    if count > 0:
        flash(f'Cannot delete course: {count} student(s) are enrolled. Reassign them first.', 'error')
    else:
        course = conn.execute("SELECT name FROM courses WHERE id = ?", (course_id,)).fetchone()
        if course:
            conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
            conn.commit()
            flash(f'Course "{course["name"]}" deleted.', 'success')

    conn.close()
    return redirect(url_for('courses.courses'))
