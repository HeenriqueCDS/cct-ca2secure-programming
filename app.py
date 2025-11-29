"""
Secure Flask Application for Globex Corporation
CCT College Dublin - Secure Programming CA2
Demonstrates comprehensive secure coding practices
"""

import os
import logging
from datetime import timedelta, datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, PasswordField, EmailField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Regexp, ValidationError
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.fernet import Fernet
from dotenv import load_dotenv
import secrets

load_dotenv()

f
app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", secrets.token_hex(32))
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///secure_app.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(
    minutes=int(os.environ.get("SESSION_LIFETIME_MINUTES", 30))
)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.session_protection = "strong"
csrf = CSRFProtect(app)

ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY")
if not ENCRYPTION_KEY:
    ENCRYPTION_KEY = Fernet.generate_key()
    print(f"Generated encryption key: {ENCRYPTION_KEY.decode()}")
    print("Add this to your .env file as ENCRYPTION_KEY")

fernet = Fernet(
    ENCRYPTION_KEY if isinstance(ENCRYPTION_KEY, bytes) else ENCRYPTION_KEY.encode()
)

logging.basicConfig(
    filename="security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


def log_security_event(level, message, user="anonymous"):
    """
    Log security events with IP and user context.

    Parameters
    ----------
    level : str
        Logging level ('info', 'warning', 'error')
    message : str
        Event message to log
    user : str, optional
        Username (default 'anonymous')
    """
    ip = request.remote_addr if request else "N/A"
    full_message = f"{message} - IP: {ip} - User: {user}"

    if level == "info":
        logging.info(full_message)
    elif level == "warning":
        logging.warning(full_message)
    elif level == "error":
        logging.error(full_message)


class User(UserMixin, db.Model):
    """
    User model with secure password hashing and account lockout.

    Attributes
    ----------
    username : str
        Unique username
    email : str
        User email address
    password_hash : str
        Hashed password using PBKDF2-SHA256
    failed_login_attempts : int
        Count of failed login attempts
    is_locked : bool
        Account lock status
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    failed_login_attempts = db.Column(db.Integer, default=0)
    is_locked = db.Column(db.Boolean, default=False)
    locked_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    sensitive_data = db.relationship(
        "SensitiveData", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        """
        Hash password using PBKDF2-SHA256.

        Parameters
        ----------
        password : str
            Plain text password
        """
        self.password_hash = generate_password_hash(
            password, method="pbkdf2:sha256", salt_length=16
        )

    def check_password(self, password):
        """
        Verify password using constant-time comparison.

        Parameters
        ----------
        password : str
            Plain text password to verify

        Returns
        -------
        bool
            True if password matches
        """
        return check_password_hash(self.password_hash, password)

    def is_account_locked(self):
        """
        Check if account is locked and handle expiration.

        Returns
        -------
        bool
            True if account is currently locked
        """
        if not self.is_locked:
            return False

        if self.locked_until and datetime.utcnow() > self.locked_until:
            self.is_locked = False
            self.failed_login_attempts = 0
            self.locked_until = None
            db.session.commit()
            return False

        return True

    def increment_failed_login(self):
        """
        Increment failed login attempts and lock if threshold exceeded.
        """
        self.failed_login_attempts += 1
        max_attempts = int(os.environ.get("MAX_LOGIN_ATTEMPTS", 5))

        if self.failed_login_attempts >= max_attempts:
            self.is_locked = True
            lockout_duration = int(os.environ.get("ACCOUNT_LOCKOUT_DURATION", 300))
            self.locked_until = datetime.utcnow() + timedelta(seconds=lockout_duration)
            log_security_event(
                "warning", f"Account locked: {self.username}", self.username
            )

        db.session.commit()

    def reset_failed_login(self):
        """
        Reset failed login attempts and update last login.
        """
        self.failed_login_attempts = 0
        self.is_locked = False
        self.locked_until = None
        self.last_login = datetime.utcnow()
        db.session.commit()


class SensitiveData(db.Model):
    """
    Model for storing encrypted sensitive data using Fernet.

    Attributes
    ----------
    user_id : int
        Foreign key to User
    data_type : str
        Type of sensitive data
    encrypted_data : bytes
        Encrypted data blob
    """

    __tablename__ = "sensitive_data"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    data_type = db.Column(db.String(50), nullable=False)
    encrypted_data = db.Column(db.LargeBinary, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_data(self, plaintext):
        """
        Encrypt data using Fernet before storage.

        Parameters
        ----------
        plaintext : str
            Data to encrypt
        """
        self.encrypted_data = fernet.encrypt(plaintext.encode())

    def get_data(self):
        """
        Decrypt and return stored data.

        Returns
        -------
        str or None
            Decrypted data or None on error
        """
        try:
            return fernet.decrypt(self.encrypted_data).decode()
        except Exception as e:
            log_security_event("error", f"Decryption failed: {str(e)}")
            return None


@login_manager.user_loader
def load_user(user_id):
    """
    Load user by ID for Flask-Login.

    Parameters
    ----------
    user_id : str
        User ID

    Returns
    -------
    User or None
        User object if found
    """
    return User.query.get(int(user_id))


class RegistrationForm(FlaskForm):
    """
    Registration form with validation and CSRF protection.

    Attributes
    ----------
    username : StringField
        Username field with validation
    email : EmailField
        Email field with validation
    password : PasswordField
        Password field with strength requirements
    """

    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Username is required"),
            Length(min=3, max=20, message="Username must be 3-20 characters"),
            Regexp(
                r"^[a-zA-Z][a-zA-Z0-9_]*$",
                message="Username must start with a letter and contain only letters, numbers, and underscores",
            ),
        ],
    )

    email = EmailField(
        "Email",
        validators=[
            DataRequired(message="Email is required"),
            Email(message="Invalid email format"),
            Length(max=254, message="Email too long"),
        ],
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required"),
            Length(min=12, max=128, message="Password must be 12-128 characters"),
        ],
    )

    def validate_password(self, field):
        """
        Validate password strength requirements.

        Parameters
        ----------
        field : PasswordField
            Password field to validate

        Raises
        ------
        ValidationError
            If password doesn't meet requirements
        """
        password = field.data

        if not any(c.isupper() for c in password):
            raise ValidationError("Password must contain at least one uppercase letter")

        if not any(c.islower() for c in password):
            raise ValidationError("Password must contain at least one lowercase letter")

        if not any(c.isdigit() for c in password):
            raise ValidationError("Password must contain at least one digit")

        if not any(c in '!@#$%^&*(),.?":{}|<>' for c in password):
            raise ValidationError(
                "Password must contain at least one special character"
            )


class LoginForm(FlaskForm):
    """
    Login form with CSRF protection.

    Attributes
    ----------
    username : StringField
        Username field
    password : PasswordField
        Password field
    """

    username = StringField(
        "Username", validators=[DataRequired(message="Username is required")]
    )
    password = PasswordField(
        "Password", validators=[DataRequired(message="Password is required")]
    )


class SensitiveDataForm(FlaskForm):
    """
    Form for submitting sensitive data.

    Attributes
    ----------
    data_type : StringField
        Type of sensitive data
    data_value : TextAreaField
        Sensitive data value
    """

    data_type = StringField("Data Type", validators=[DataRequired(), Length(max=50)])
    data_value = TextAreaField(
        "Data Value", validators=[DataRequired(), Length(max=1000)]
    )


@app.after_request
def add_security_headers(response):
    """
    Add security headers to all responses.

    Parameters
    ----------
    response : Response
        Flask response object

    Returns
    -------
    Response
        Modified response with security headers
    """
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "font-src 'self';"
    )

    if request.is_secure:
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )

    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    return response


@app.before_request
def log_request():
    """
    Log requests for security monitoring.
    """
    if request.endpoint not in ["static"]:
        log_security_event(
            "info",
            f"{request.method} {request.path}",
            current_user.username if current_user.is_authenticated else "anonymous",
        )


@app.route("/")
def index():
    """
    Render home page.

    Returns
    -------
    str
        Rendered HTML template
    """
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    Handle user registration with validation and password hashing.

    Returns
    -------
    str or Response
        Rendered template or redirect
    """
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = RegistrationForm()

    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.email.data)
        ).first()

        if existing_user:
            flash(
                "Registration failed. Please check your information and try again.",
                "error",
            )
            log_security_event(
                "warning",
                f"Registration attempt with existing credentials: {form.username.data}",
            )
            return redirect(url_for("register"))

        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        log_security_event(
            "info", f"New user registered: {user.username}", user.username
        )
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    Handle user login with brute force protection.

    Returns
    -------
    str or Response
        Rendered template or redirect
    """
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user and user.is_account_locked():
            flash(
                "Account is locked due to too many failed login attempts. Please try again later.",
                "error",
            )
            log_security_event(
                "warning", f"Login attempt on locked account: {form.username.data}"
            )
            return redirect(url_for("login"))

        if user and user.check_password(form.password.data):
            user.reset_failed_login()
            session.clear()
            login_user(user)
            session.permanent = True

            log_security_event(
                "info", f"Successful login: {user.username}", user.username
            )
            flash("Login successful!", "success")

            next_page = request.args.get("next")
            if next_page and next_page.startswith("/"):
                return redirect(next_page)
            return redirect(url_for("dashboard"))
        else:
            if user:
                user.increment_failed_login()

            flash("Invalid credentials. Please try again.", "error")
            log_security_event(
                "warning", f"Failed login attempt for: {form.username.data}"
            )

    return render_template("login.html", form=form)


@app.route("/dashboard")
@login_required
def dashboard():
    """
    Render user dashboard with decrypted sensitive data.

    Returns
    -------
    str
        Rendered dashboard template
    """
    user_data = SensitiveData.query.filter_by(user_id=current_user.id).all()

    decrypted_data = []
    for item in user_data:
        decrypted_value = item.get_data()
        if decrypted_value:
            decrypted_data.append(
                {
                    "id": item.id,
                    "type": item.data_type,
                    "value": decrypted_value,
                    "created": item.created_at,
                }
            )

    return render_template(
        "dashboard.html", user=current_user, sensitive_data=decrypted_data
    )


@app.route("/add-sensitive-data", methods=["GET", "POST"])
@login_required
def add_sensitive_data():
    """
    Handle adding encrypted sensitive data.

    Returns
    -------
    str or Response
        Rendered template or redirect
    """
    form = SensitiveDataForm()

    if form.validate_on_submit():
        sensitive = SensitiveData(
            user_id=current_user.id, data_type=form.data_type.data
        )
        sensitive.set_data(form.data_value.data)

        db.session.add(sensitive)
        db.session.commit()

        log_security_event(
            "info",
            f"Sensitive data added: {form.data_type.data}",
            current_user.username,
        )
        flash("Sensitive data stored securely!", "success")
        return redirect(url_for("dashboard"))

    return render_template("add_sensitive_data.html", form=form)


@app.route("/logout")
@login_required
def logout():
    """
    Handle user logout with session cleanup.

    Returns
    -------
    Response
        Redirect to index
    """
    log_security_event(
        "info", f"User logged out: {current_user.username}", current_user.username
    )
    logout_user()
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(e):
    """
    Handle 404 errors.

    Parameters
    ----------
    e : Exception
        Error object

    Returns
    -------
    tuple
        Rendered template and status code
    """
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(e):
    """
    Handle 500 errors.

    Parameters
    ----------
    e : Exception
        Error object

    Returns
    -------
    tuple
        Rendered template and status code
    """
    log_security_event("error", f"Server error: {str(e)}")
    return render_template("500.html"), 500


@app.errorhandler(403)
def forbidden(e):
    """
    Handle 403 errors.

    Parameters
    ----------
    e : Exception
        Error object

    Returns
    -------
    tuple
        Rendered template and status code
    """
    log_security_event("warning", f"Forbidden access attempt")
    return render_template("403.html"), 403


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")

    print("Starting Flask application...")
    print("Access the application at: http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
