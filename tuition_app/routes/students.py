"""
routes/students.py - Student CRUD operations
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db
from routes.auth import login_required

students_bp = Blueprint('students', __name__)

@students_bp.route('/students')
@login_required
def students():
    conn = get_db()
    search = request.args.get('search', '').strip()
    course_filter = request.args.get('course_id', '')

    query = """
        SELECT s.*, c.name as course_name, c.fees as course_fees,
               COALESCE(SUM(fp.amount), 0) as total_paid
        FROM students s
        LEFT JOIN courses c ON s.course_id = c.id
        LEFT JOIN fee_payments fp ON fp.student_id = s.id
        WHERE 1=1
    """
    params = []

    if search:
        query += " AND (s.name LIKE ? OR s.email LIKE ? OR s.phone LIKE ?)"
        params += [f'%{search}%', f'%{search}%', f'%{search}%']

    if course_filter:
        query += " AND s.course_id = ?"
        params.append(course_filter)

    query += " GROUP BY s.id ORDER BY s.created_at DESC"

    students_list = conn.execute(query, params).fetchall()
    courses = conn.execute("SELECT * FROM courses ORDER BY name").fetchall()
    conn.close()

    return render_template('students.html',
        students=students_list,
        courses=courses,
        search=search,
        course_filter=course_filter
    )

@students_bp.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student():
    conn = get_db()
    courses = conn.execute("SELECT * FROM courses ORDER BY name").fetchall()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        course_id = request.form.get('course_id') or None

        if not name:
            flash('Student name is required.', 'error')
        else:
            conn.execute(
                "INSERT INTO students (name, phone, email, course_id) VALUES (?,?,?,?)",
                (name, phone, email, course_id)
            )
            conn.commit()
            flash(f'Student "{name}" added successfully!', 'success')
            conn.close()
            return redirect(url_for('students.students'))

    conn.close()
    return render_template('student_form.html', courses=courses, student=None)

@students_bp.route('/students/edit/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    courses = conn.execute("SELECT * FROM courses ORDER BY name").fetchall()

    if not student:
        flash('Student not found.', 'error')
        conn.close()
        return redirect(url_for('students.students'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        course_id = request.form.get('course_id') or None

        if not name:
            flash('Student name is required.', 'error')
        else:
            conn.execute(
                "UPDATE students SET name=?, phone=?, email=?, course_id=? WHERE id=?",
                (name, phone, email, course_id, student_id)
            )
            conn.commit()
            flash(f'Student "{name}" updated successfully!', 'success')
            conn.close()
            return redirect(url_for('students.students'))

    conn.close()
    return render_template('student_form.html', student=student, courses=courses)

@students_bp.route('/students/delete/<int:student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    conn = get_db()
    student = conn.execute("SELECT name FROM students WHERE id = ?", (student_id,)).fetchone()
    if student:
        # Delete related records first
        conn.execute("DELETE FROM fee_payments WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        flash(f'Student "{student["name"]}" deleted.', 'success')
    else:
        flash('Student not found.', 'error')
    conn.close()
    return redirect(url_for('students.students'))

@students_bp.route('/students/view/<int:student_id>')
@login_required
def view_student(student_id):
    conn = get_db()
    student = conn.execute("""
        SELECT s.*, c.name as course_name, c.fees as course_fees, c.duration
        FROM students s
        LEFT JOIN courses c ON s.course_id = c.id
        WHERE s.id = ?
    """, (student_id,)).fetchone()

    if not student:
        flash('Student not found.', 'error')
        conn.close()
        return redirect(url_for('students.students'))

    payments = conn.execute("""
        SELECT * FROM fee_payments WHERE student_id = ?
        ORDER BY payment_date DESC
    """, (student_id,)).fetchall()

    attendance = conn.execute("""
        SELECT * FROM attendance WHERE student_id = ?
        ORDER BY date DESC LIMIT 30
    """, (student_id,)).fetchall()

    total_paid = sum(p['amount'] for p in payments)
    pending = max(0, (student['course_fees'] or 0) - total_paid)

    present_count = sum(1 for a in attendance if a['status'] == 'Present')
    absent_count = sum(1 for a in attendance if a['status'] == 'Absent')

    conn.close()
    return render_template('student_detail.html',
        student=student,
        payments=payments,
        attendance=attendance,
        total_paid=total_paid,
        pending=pending,
        present_count=present_count,
        absent_count=absent_count
    )
