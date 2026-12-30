from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from functools import wraps
from datetime import datetime, timedelta
import secrets
import os

load_dotenv()

app = Flask(__name__)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-later')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///secureauth.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# USER DATABASE MODEL

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    is_verified = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, server_default=db.func.now())

class OTP(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    code = db.Column(db.String(6), nullable=False)

    expires_at = db.Column(db.DateTime, nullable=False)

class PasswordResetOTP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    code = db.Column(db.String(6), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)

# LOGIN REQUIRED DECORATOR

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if 'user_id' not in session:
            flash("Please login first.", "warning")
            return redirect(url_for('login'))

        return function(*args, **kwargs)

    return wrapper


# HOME PAGE

@app.route('/')
def home():

    return redirect(url_for('login'))


# REGISTRATION

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        terms = request.form.get('terms')

        if len(name) < 3:
            flash("Name must contain at least 3 characters.", "danger")

        elif '@' not in email or '.' not in email:
            flash("Enter a valid email address.", "danger")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")

        elif password != confirm_password:
            flash("Passwords do not match.", "danger")

        elif not terms:
            flash("Accept the Terms and Conditions.", "danger")

        elif User.query.filter_by(email=email).first():
            flash("Email already registered.", "danger")

        else:

            new_user = User(
                name=name,
                email=email,
                password=generate_password_hash(password),
                is_verified=False
            )

            db.session.add(new_user)
            db.session.commit()

            # Generate OTP
            otp = str(secrets.randbelow(900000) + 100000)

            new_otp = OTP(
                user_id=new_user.id,
                code=otp,
                expires_at=datetime.utcnow() + timedelta(minutes=5)
            )

            db.session.add(new_otp)
            db.session.commit()

            # Display OTP in terminal
            print("\n================================")
            print("       SECUREAUTH OTP")
            print("================================")
            print("Email:", email)
            print("Your OTP is:", otp)
            print("Valid for: 5 minutes")
            print("================================\n")

            flash("Registration successful! Check your terminal for OTP.", "success")

            return redirect(url_for('verify', email=email))

    return render_template('register.html')


# LOGIN

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        if user:
            print("User found:", user.email)
            print("Password correct:",
                  check_password_hash(user.password, password))
            print("Verified:", user.is_verified)

        if user and check_password_hash(user.password, password):
            if not user.is_verified:
                flash("Please verify your email first.", "warning")
                return redirect(url_for('verify', email=user.email))

            session.clear()
            session['user_id'] = user.id
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))

        flash("Invalid email or password.", "danger")

    return render_template('login.html')


# DASHBOARD

@app.route('/dashboard')
@login_required
def dashboard():

    user = db.session.get(User, session['user_id'])

    return render_template('dashboard.html', user=user)


# LOGOUT

@app.route('/logout')
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for('login'))


# FORGOT PASSWORD

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()

        user = User.query.filter_by(email=email).first()

        if not user:
            flash("No account found with this email.", "danger")
            return redirect(url_for('forgot_password'))

        PasswordResetOTP.query.filter_by(user_id=user.id).delete()

        otp = str(secrets.randbelow(900000) + 100000)

        reset_otp = PasswordResetOTP(
            user_id=user.id,
            code=otp,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )

        db.session.add(reset_otp)
        db.session.commit()

        print("\n===== PASSWORD RESET OTP =====")
        print("Email:", email)
        print("OTP:", otp)
        print("Valid for 5 minutes")
        print("==============================\n")

        flash("OTP generated. Check your terminal.", "success")
        return redirect(url_for('reset_password', email=email))

    return render_template('forgot_password.html')


# RESET PASSWORD

@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    email = request.args.get('email', '').strip().lower()
    user = User.query.filter_by(email=email).first()

    if not user:
        flash("Invalid email address.", "danger")
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        otp = request.form.get('otp', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        record = PasswordResetOTP.query.filter_by(
            user_id=user.id
        ).order_by(PasswordResetOTP.id.desc()).first()

        if not record or record.code != otp:
            flash("Invalid OTP.", "danger")

        elif datetime.utcnow() > record.expires_at:
            flash("OTP expired. Request a new one.", "danger")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")

        elif password != confirm_password:
            flash("Passwords do not match.", "danger")

        else:
            user.password = generate_password_hash(password)
            PasswordResetOTP.query.filter_by(user_id=user.id).delete()
            db.session.commit()

            flash("Password reset successful! Please login.", "success")
            return redirect(url_for('login'))

    return render_template('reset_password.html', email=email)

# EMAIL VERIFICATION
@app.route('/verify', methods=['GET', 'POST'])
def verify():

    email = request.args.get('email', '').strip().lower()

    user = User.query.filter_by(email=email).first()

    if not user:
        flash("User not found.", "danger")
        return redirect(url_for('register'))

    if user.is_verified:
        flash("Email already verified.", "info")
        return redirect(url_for('login'))

    if request.method == 'POST':

        entered_otp = request.form.get('otp', '').strip()

        otp_record = OTP.query.filter_by(
            user_id=user.id
        ).order_by(OTP.id.desc()).first()

        if otp_record and otp_record.code == entered_otp:

            if datetime.utcnow() <= otp_record.expires_at:

                user.is_verified = True

                OTP.query.filter_by(user_id=user.id).delete()

                db.session.commit()

                flash("Email verified successfully! Please login.", "success")

                return redirect(url_for('login'))

            else:
                flash("OTP expired. Please request a new OTP.", "danger")

        else:
            flash("Invalid OTP. Try again.", "danger")

    return render_template('verify.html', email=email)

# CREATE DATABASE AND RUN APPLICATION

with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)