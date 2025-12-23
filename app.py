import re

from flask import Flask, render_template, request, redirect, url_for, session, flash
from config import Config
from database import db
import os
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

def initialize_database():
    try:
        if not db.test_connection():
            print('Database connection failed. Please check your MySQL configuration.')
            return False
        
        db.initialize_default_students()
        return True
    except Exception as e:
        print(f"Database initialization error: {e}")
        print('Database initialization failed. Please check your MySQL setup.')
        return False

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Handle both email and student ID from the 'email' field
        identifier = request.form.get('email', '').strip()  # Changed from student_id to email
        password = request.form.get('password', '')
        
        client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR', 'unknown'))
        
        if not identifier or not password:
            flash('Please enter both email/student ID and password.', 'error')
            db.log_login_attempt(identifier, client_ip, False)
            return redirect(url_for('login'))
        
        # Try to authenticate as student ID first
        student = db.verify_student_credentials(identifier, password)
        
        if not student:
            # If not found as student ID, try as email
            student = db.get_student_by_email(identifier)
            if student:
                # Verify with student_id from email lookup
                student = db.verify_student_credentials(student['student_id'], password)
        
        if student:
            session['logged_in'] = True
            session['student_id'] = student['student_id']
            session['student_name'] = student['name']
            session['student_email'] = student['email']
            session['login_time'] = datetime.now().isoformat()
            
            db.log_login_attempt(student['student_id'], client_ip, True)
            
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            db.log_login_attempt(identifier, client_ip, False)
            flash('Invalid credentials. Please try again.', 'error')
        
        return redirect(url_for('login'))
    
    return render_template('login.html', error=request.args.get('error'), success=request.args.get('success'))

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login', error='Please login to access your dashboard'))
    
    student_id = session.get('student_id')
    
    student = db.get_student_by_id(student_id)
    if not student:
        session.clear()
        return redirect(url_for('login', error='Student account not found. Please login again.'))
    
    return render_template('dashboard.html',
                         student_id=student['student_id'],
                         student_name=student['name'],
                         student_email=student['email'])

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not all([student_id, name, email, password, confirm_password]):
            return render_template('signup.html', error='All fields are required')
        
        if password != confirm_password:
            return render_template('signup.html', error='Passwords do not match')
        
        if len(password) < 4:
            return render_template('signup.html', error='Password must be at least 4 characters')
        
        if not re.match(r'^STU\d{3}$', student_id, re.IGNORECASE):
            return render_template('signup.html', error='Student ID must be in format STU001')
        
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
            return render_template('signup.html', error='Please enter a valid email')
        
        try:
            result = db.create_student(student_id, password, name, email)
            if result is not None:
                flash('Account created successfully! Please login.', 'success')
                return redirect(url_for('login'))
            else:
                return render_template('signup.html', error='Failed to create account. Student ID may already exist.')
        except Exception as e:
            print(f"Error creating account: {e}")
            return render_template('signup.html', error='Database error occurred. Please try again.')
    
    return render_template('signup.html')

@app.route('/create_user', methods=['GET', 'POST'])
def create_user():
    if not session.get('logged_in'):
        return redirect(url_for('login', error='Please login to access this feature'))
    
    if request.method == 'POST':
        student_id = request.form.get('student_id', '').strip()
        password = request.form.get('password', '')
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        
        if not all([student_id, password, name, email]):
            return render_template('create_user.html', error='All fields are required')
        
        existing_student = db.get_student_by_id(student_id)
        if existing_student:
            return render_template('create_user.html', error='Student ID already exists')
        
        try:
            result = db.create_student(student_id, password, name, email)
            if result is not None:
                flash(f'User {student_id} created successfully!', 'success')
                return redirect(url_for('dashboard'))
            else:
                return render_template('create_user.html', error='Failed to create user. Please try again.')
        except Exception as e:
            print(f"Error creating user: {e}")
            return render_template('create_user.html', error='Database error occurred. Please try again.')
    
    return render_template('create_user.html')

@app.errorhandler(500)
def internal_error(error):
    return "Internal server error occurred", 500

@app.teardown_appcontext
def teardown_db(exception):
    # Only disconnect if there's an actual exception or if we're in production
    # In debug mode, keep connections open for better performance
    if exception or not app.debug:
        db.disconnect()

if __name__ == '__main__':
    if initialize_database():
        print("Database initialized successfully")
    else:
        print("Database initialization failed - running with limited functionality")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
