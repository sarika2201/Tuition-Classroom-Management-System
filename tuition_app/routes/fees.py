"""
routes/fees.py - Fee payment management
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db
from routes.auth import login_required
from datetime import datetime

fees_bp = Blueprint('fees', __name__)

@fees_bp.route('/fees')
@fees_bp.route('/fees/<int:student_id>')
@login_required
def fees(student_id=None):
    conn = get_db()

    # Summary stats
    total_collected = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM fee_payments"
    ).fetchone()[0]

    total_expected = conn.execute("""
        SELECT COALESCE(SUM(c.fees), 0)
        FROM students s JOIN courses c ON s.course_id = c.id
    """).fetchone()[0]

    # All students with fee status
    students = conn.execute("""
        SELECT s.id, s.name, c.name as course_name, c.fees as course_fees,
               COALESCE(SUM(fp.amount), 0) as paid,
               (c.fees - COALESCE(SUM(fp.amount), 0)) as pending
        FROM students s
        LEFT JOIN courses c ON s.course_id = c.id
        LEFT JOIN fee_payments fp ON fp.student_id = s.id
        GROUP BY s.id
        ORDER BY pending DESC, s.name
    """).fetchall()

    # Payment history
    payments = conn.execute("""
        SELECT fp.*, s.name as student_name, c.name as course_name
        FROM fee_payments fp
        JOIN students s ON fp.student_id = s.id
        LEFT JOIN courses c ON s.course_id = c.id
        ORDER BY fp.payment_date DESC, fp.created_at DESC
        LIMIT 50
    """).fetchall()

    # If a specific student is selected
    selected_student = None
    if student_id:
        selected_student = conn.execute(
            "SELECT s.*, c.name as course_name, c.fees FROM students s LEFT JOIN courses c ON s.course_id = c.id WHERE s.id = ?",
            (student_id,)
        ).fetchone()

    all_students = conn.execute("SELECT id, name FROM students ORDER BY name").fetchall()
    current_month = datetime.now().strftime('%B %Y')
    conn.close()

    return render_template('fees.html',
        total_collected=total_collected,
        total_expected=total_expected,
        total_pending=max(0, total_expected - total_collected),
        students=students,
        payments=payments,
        selected_student=selected_student,
        all_students=all_students,
        current_month=current_month
    )

@fees_bp.route('/fees/record', methods=['POST'])
@login_required
def record_payment():
    student_id = request.form.get('student_id')
    amount = request.form.get('amount')
    month = request.form.get('month', '').strip()
    payment_date = request.form.get('payment_date', datetime.now().strftime('%Y-%m-%d'))
    notes = request.form.get('notes', '').strip()

    if not student_id or not amount or not month:
        flash('Student, amount, and month are required.', 'error')
        return redirect(url_for('fees.fees'))

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError()
    except ValueError:
        flash('Please enter a valid payment amount.', 'error')
        return redirect(url_for('fees.fees'))

    conn = get_db()
    conn.execute(
        "INSERT INTO fee_payments (student_id, amount, payment_date, month, notes) VALUES (?,?,?,?,?)",
        (student_id, amount, payment_date, month, notes)
    )
    conn.commit()

    student = conn.execute("SELECT name FROM students WHERE id = ?", (student_id,)).fetchone()
    conn.close()

    flash(f'Payment of ₹{amount:,.0f} recorded for {student["name"]}!', 'success')
    return redirect(url_for('fees.fees'))

@fees_bp.route('/fees/delete/<int:payment_id>', methods=['POST'])
@login_required
def delete_payment(payment_id):
    conn = get_db()
    conn.execute("DELETE FROM fee_payments WHERE id = ?", (payment_id,))
    conn.commit()
    conn.close()
    flash('Payment record deleted.', 'success')
    return redirect(url_for('fees.fees'))
