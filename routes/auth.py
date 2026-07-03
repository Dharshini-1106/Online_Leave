from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import User
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'Dharshini' and password == 'Dharshu@11':
            admin_user = User('Dharshini', 'admin@example.com', '', True, False)
            admin_user._id = 'admin'  # Dummy ID for login
            login_user(admin_user)
            return redirect(url_for('admin.admin_dashboard'))
        user = User.get_by_username(username)
        if user and check_password_hash(user.password, password):
            login_user(user)
            if user.is_admin:
                return redirect(url_for('admin.admin_dashboard'))
            elif user.is_staff:
                return redirect(url_for('staff.staff_dashboard'))
            else:
                return redirect(url_for('leave.apply'))
        flash('Invalid username or password')
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        is_admin = False  
        user = User(username, email, hashed_password, is_admin, False)
        user.save()
        flash('Registration successful')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
