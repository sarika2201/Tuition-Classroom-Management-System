"""
routes/auth.py - Authentication routes (login/logout)
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import get_db, hash_password

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    """Redirect root to dashboard or login"""
    if 'admin_id' in session:
        return redirect(url_for('dashboard.dashboard'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    if 'admin_id' in session:
        return redirect(url_for('dashboard.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        conn = get_db()
        admin = conn.execute(
            "SELECT * FROM admins WHERE username = ? AND password = ?",
            (username, hash_password(password))
        ).fetchone()
        conn.close()

        if admin:
            session['admin_id'] = admin['id']
            session['admin_name'] = admin['username']
            flash('Welcome back, ' + admin['username'] + '!', 'success')
            return redirect(url_for('dashboard.dashboard'))
        else:
            flash('Invalid username or password.', 'error')

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    """Clear session and redirect to login"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

def login_required(f):
    """Decorator to protect routes that require authentication"""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated
