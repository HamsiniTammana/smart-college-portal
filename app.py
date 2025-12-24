from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'college_secret'

# Connect to DB
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Initialize DB
def init_db():
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        staff_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        message TEXT NOT NULL
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        status TEXT NOT NULL
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS marks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        subject TEXT NOT NULL,
        mid_mark INTEGER NOT NULL
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS class_schedule (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        staff_id INTEGER NOT NULL,
        subject TEXT NOT NULL,
        day TEXT NOT NULL,
        time TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

init_db()

# Routes
@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['role'] = user['role']
            if user['role']=='admin': return redirect('/admin_dashboard')
            elif user['role']=='staff': return redirect('/staff_dashboard')
            elif user['role']=='student': return redirect('/student_dashboard')
            elif user['role']=='placement officer': return redirect('/placement_dashboard')
        else:
            return "Invalid Credentials!"
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if 'role' not in session or session['role'] != 'admin':
        return "Access Denied!"
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        role = request.form['role']
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username,password,role) VALUES (?,?,?)',
                         (username,password,role))
            conn.commit()
        except sqlite3.IntegrityError:
            return "Username already exists!"
        finally:
            conn.close()
        return redirect('/admin_dashboard')
    return render_template('register.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if session.get('role') != 'admin': return "Access Denied!"
    conn = get_db_connection()
    users = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    return render_template('admin_dashboard.html', users=users)

@app.route('/staff_dashboard')
def staff_dashboard():
    if session.get('role') != 'staff': return "Access Denied!"
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM users WHERE role="student"').fetchall()
    conn.close()
    return render_template('staff_dashboard.html', students=students)

@app.route('/student_dashboard')
def student_dashboard():
    if session.get('role') != 'student': return "Access Denied!"
    conn = get_db_connection()
    notifications = conn.execute('SELECT * FROM notifications WHERE student_id=?',
                                 (session['user_id'],)).fetchall()
    conn.close()
    return render_template('student_dashboard.html', notifications=notifications)

@app.route('/placement_dashboard')
def placement_dashboard():
    if session.get('role') != 'placement officer': return "Access Denied!"
    return render_template('placement_dashboard.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)
