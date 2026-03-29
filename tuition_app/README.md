# 🎓 EduAdmin — Tuition Class Management System

A full-stack web application built with **Flask + SQLite** to manage tuition classes, students, fees, and attendance.

---

## 🚀 Quick Setup (3 Steps)

### Step 1 — Install Python & Flask

Make sure you have **Python 3.8+** installed. Then install Flask:

```bash
pip install Flask
```

Or install all dependencies from requirements file:

```bash
pip install -r requirements.txt
```

---

### Step 2 — Run the Application

```bash
cd tuition_app
python app.py
```

You'll see:
```
✅ Database initialized
🚀 Starting Tuition Management System...
📌 Open http://127.0.0.1:5000 in your browser
🔑 Default login: admin / admin123
```

---

### Step 3 — Open in Browser

Go to **http://127.0.0.1:5000**

Login with:
- **Username:** `admin`
- **Password:** `admin123`

---

## 📁 Project Structure

```
tuition_app/
│
├── app.py                  # Main Flask app — registers all blueprints
├── database.py             # SQLite setup, table creation, seed data
├── requirements.txt        # Python dependencies
│
├── routes/                 # Modular route handlers (Flask Blueprints)
│   ├── __init__.py
│   ├── auth.py             # Login / logout / session management
│   ├── dashboard.py        # Dashboard stats and summaries
│   ├── students.py         # Student CRUD + search + filter
│   ├── courses.py          # Course CRUD
│   ├── fees.py             # Fee recording, history, defaulters
│   └── attendance.py       # Attendance marking and history
│
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Base layout with sidebar + topbar
│   ├── login.html          # Login page
│   ├── dashboard.html      # Main dashboard
│   ├── students.html       # Student list with search/filter
│   ├── student_form.html   # Add/edit student form
│   ├── student_detail.html # Student profile view
│   ├── courses.html        # Course cards view
│   ├── course_form.html    # Add/edit course form
│   ├── fees.html           # Fee management + history
│   ├── attendance.html     # Attendance marking
│   └── attendance_history.html
│
└── static/
    └── css/
        └── style.css       # Complete custom stylesheet
```

---

## ✨ Features

| Module | Features |
|--------|----------|
| 🔐 Auth | Admin login, secure session, logout |
| 🏠 Dashboard | Student count, course count, fee stats, defaulters, recent payments |
| 👨‍🎓 Students | Add/Edit/Delete, search by name/email/phone, filter by course, profile view |
| 📚 Courses | Add/Edit/Delete courses with fees and duration |
| 💰 Fees | Record payments, track paid/pending, highlight defaulters, payment history |
| 📋 Attendance | Mark present/absent per day, bulk mark, history and percentage |

---

## 🗄️ Database Schema

| Table | Key Columns |
|-------|------------|
| `admins` | id, username, password (SHA-256 hashed) |
| `courses` | id, name, duration, fees, description |
| `students` | id, name, phone, email, course_id, join_date |
| `fee_payments` | id, student_id, amount, payment_date, month, notes |
| `attendance` | id, student_id, date, status (Present/Absent) |

---

## 🔧 Configuration

To change the admin password, update in `database.py`:
```python
c.execute(
    "INSERT INTO admins (username, password) VALUES (?, ?)",
    ('admin', hash_password('your_new_password'))
)
```

To run in production mode, change in `app.py`:
```python
app.secret_key = 'your-strong-random-secret-key'
app.run(debug=False, host='0.0.0.0', port=5000)
```

---

## 📦 Dependencies

- **Flask 3.x** — Web framework
- **SQLite3** — Built into Python, no installation needed
- **Google Fonts** — Outfit + JetBrains Mono (loaded via CDN)

No other packages required!
