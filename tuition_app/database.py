"""
database.py - SQLite database setup and initialization
Creates all tables and seeds default admin user
"""

import sqlite3
import hashlib
import os

DB_PATH = 'tuition.db'

def get_db():
    """Get database connection with row factory for dict-like access"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password):
    """Simple SHA-256 password hashing"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    """Initialize all database tables and seed default admin"""
    conn = get_db()
    c = conn.cursor()

    # Admin users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Courses table
    c.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            duration TEXT NOT NULL,
            fees REAL NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Students table
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            course_id INTEGER,
            join_date DATE DEFAULT CURRENT_DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    ''')

    # Fee payments table
    c.execute('''
        CREATE TABLE IF NOT EXISTS fee_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_date DATE DEFAULT CURRENT_DATE,
            month TEXT NOT NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    ''')

    # Attendance table
    c.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date DATE NOT NULL,
            status TEXT CHECK(status IN ('Present', 'Absent')) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id),
            UNIQUE(student_id, date)
        )
    ''')

    # Seed default admin if not exists
    c.execute("SELECT COUNT(*) FROM admins WHERE username = 'admin'")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO admins (username, password) VALUES (?, ?)",
            ('admin', hash_password('admin123'))
        )

    # Seed sample courses if empty
    c.execute("SELECT COUNT(*) FROM courses")
    if c.fetchone()[0] == 0:
        sample_courses = [
            ('Mathematics', '6 Months', 1500.00, 'Algebra, Geometry, Calculus'),
            ('Science', '6 Months', 1800.00, 'Physics, Chemistry, Biology'),
            ('English', '3 Months', 1000.00, 'Grammar, Writing, Speaking'),
            ('Computer Science', '4 Months', 2000.00, 'Programming, Web Dev, Databases'),
        ]
        c.executemany(
            "INSERT INTO courses (name, duration, fees, description) VALUES (?,?,?,?)",
            sample_courses
        )

    conn.commit()
    conn.close()
