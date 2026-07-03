from flask import Flask, redirect, url_for
from flask_login import LoginManager
from flask_mail import Mail
from config import Config
app = Flask(__name__)
app.config.from_object(Config)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
mail = Mail(app)
app.mail = mail
@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.get_by_id(user_id)
@app.route('/')
def index():
    return redirect(url_for('auth.login'))
from routes.auth import auth_bp
app.register_blueprint(auth_bp)
from routes.leave import leave_bp
app.register_blueprint(leave_bp)
from routes.admin import admin_bp
app.register_blueprint(admin_bp)
from routes.staff import staff_bp
app.register_blueprint(staff_bp)
if __name__ == '__main__':
    app.run(debug=True)
