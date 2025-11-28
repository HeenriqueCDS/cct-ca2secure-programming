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
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, PasswordField, EmailField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Regexp, ValidationError
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.fernet import Fernet
from dotenv import load_dotenv
import secrets

# Load environment variables
load_dotenv()

# =============================================================================
# Application Configuration
# =============================================================================

app = Flask(__name__)

# Security Configuration - NEVER hardcode secrets in production!
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///secure_app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Session Security - Critical for preventing session hijacking
app.config['SESSION_COOKIE_SECURE'] = True  # Only send cookies over HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Prevent JavaScript access to cookies
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(
    minutes=int(os.environ.get('SESSION_LIFETIME_MINUTES', 30))
)

# Initialize Extensions
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.session_protection = 'strong'  # Detect session hijacking attempts
csrf = CSRFProtect(app)

# Encryption key for sensitive data
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY')
if not ENCRYPTION_KEY:
    ENCRYPTION_KEY = Fernet.generate_key()
    print(f"Generated encryption key: {ENCRYPTION_KEY.decode()}")
    print("Add this to your .env file as ENCRYPTION_KEY")

fernet = Fernet(ENCRYPTION_KEY if isinstance(ENCRYPTION_KEY, bytes) else ENCRYPTION_KEY.encode())

# Configure Security Logging
logging.basicConfig(
    filename='security.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

def log_security_event(level, message, user='anonymous'):
    """Log security events with context"""
    ip = request.remote_addr if request else 'N/A'
    full_message = f"{message} - IP: {ip} - User: {user}"
    
    if level == 'info':
        logging.info(full_message)
    elif level == 'warning':
        logging.warning(full_message)
    elif level == 'error':
        logging.error(full_message)

# =============================================================================
# Database Models
# =============================================================================

class User(UserMixin, db.Model):
    """
    User model with secure password storage and account lockout
    
    Security Features:
    - Password hashing using PBKDF2-SHA256
    - Failed login attempt tracking
    - Account lockout mechanism
    - Email validation
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    failed_login_attempts = db.Column(db.Integer, default=0)
    is_locked = db.Column(db.Boolean, default=False)
    locked_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Relationship to sensitive data
    sensitive_data = db.relationship('SensitiveData', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """
        Hash password using PBKDF2-SHA256 with salt
        
        Security: Uses werkzeug's generate_password_hash which implements
        PBKDF2-SHA256 with 260,000 iterations (as of Werkzeug 3.0)
        """
        self.password_hash = generate_password_hash(
            password, 
            method='pbkdf2:sha256',
            salt_length=16
        )
    
    def check_password(self, password):
        """
        Verify password against hash using constant-time comparison
        
        Security: check_password_hash uses constant-time comparison
        to prevent timing attacks
        """
        return check_password_hash(self.password_hash, password)
    
    def is_account_locked(self):
        """Check if account is currently locked"""
        if not self.is_locked:
            return False
        
        # Check if lockout period has expired
        if self.locked_until and datetime.utcnow() > self.locked_until:
            self.is_locked = False
            self.failed_login_attempts = 0
            self.locked_until = None
            db.session.commit()
            return False
        
        return True
    
    def increment_failed_login(self):
        """Increment failed login attempts and lock account if threshold exceeded"""
        self.failed_login_attempts += 1
        max_attempts = int(os.environ.get('MAX_LOGIN_ATTEMPTS', 5))
        
        if self.failed_login_attempts >= max_attempts:
            self.is_locked = True
            lockout_duration = int(os.environ.get('ACCOUNT_LOCKOUT_DURATION', 300))
            self.locked_until = datetime.utcnow() + timedelta(seconds=lockout_duration)
            log_security_event('warning', f'Account locked: {self.username}', self.username)
        
        db.session.commit()
    
    def reset_failed_login(self):
        """Reset failed login attempts on successful login"""
        self.failed_login_attempts = 0
        self.is_locked = False
        self.locked_until = None
        self.last_login = datetime.utcnow()
        db.session.commit()


class SensitiveData(db.Model):
    """
    Model for storing encrypted sensitive information
    
    Security Features:
    - Data encrypted at rest using Fernet (AES-128-CBC)
    - Automatic encryption/decryption
    - User-specific data isolation
    """
    __tablename__ = 'sensitive_data'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    data_type = db.Column(db.String(50), nullable=False)  # e.g., 'credit_card', 'ssn'
    encrypted_data = db.Column(db.LargeBinary, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_data(self, plaintext):
        """
        Encrypt data before storage using Fernet (symmetric encryption)
        
        Security: Fernet provides authenticated encryption (AES-128-CBC + HMAC)
        """
        self.encrypted_data = fernet.encrypt(plaintext.encode())
    
    def get_data(self):
        """Decrypt data for retrieval"""
        try:
            return fernet.decrypt(self.encrypted_data).decode()
        except Exception as e:
            log_security_event('error', f'Decryption failed: {str(e)}')
            return None


@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login"""
    return User.query.get(int(user_id))


# =============================================================================
# Forms with Comprehensive Validation
# =============================================================================

class RegistrationForm(FlaskForm):
    """
    Registration form with comprehensive server-side validation
    
    Security Features:
    - Username whitelist validation (alphanumeric + underscore)
    - Strong password requirements
    - Email format validation
    - CSRF protection (automatic via Flask-WTF)
    """
    username = StringField('Username', validators=[
        DataRequired(message='Username is required'),
        Length(min=3, max=20, message='Username must be 3-20 characters'),
        Regexp(
            r'^[a-zA-Z][a-zA-Z0-9_]*$', 
            message='Username must start with a letter and contain only letters, numbers, and underscores'
        )
    ])
    
    email = EmailField('Email', validators=[
        DataRequired(message='Email is required'),
        Email(message='Invalid email format'),
        Length(max=254, message='Email too long')
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required'),
        Length(min=12, max=128, message='Password must be 12-128 characters')
    ])
    
    def validate_password(self, field):
        """
        Custom password strength validation
        
        Requirements:
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
        - At least one special character
        """
        password = field.data
        
        if not any(c.isupper() for c in password):
            raise ValidationError('Password must contain at least one uppercase letter')
        
        if not any(c.islower() for c in password):
            raise ValidationError('Password must contain at least one lowercase letter')
        
        if not any(c.isdigit() for c in password):
            raise ValidationError('Password must contain at least one digit')
        
        if not any(c in '!@#$%^&*(),.?":{}|<>' for c in password):
            raise ValidationError('Password must contain at least one special character')


class LoginForm(FlaskForm):
    """
    Login form with CSRF protection
    
    Security: All forms use CSRF tokens automatically via Flask-WTF
    """
    username = StringField('Username', validators=[
        DataRequired(message='Username is required')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required')
    ])


class SensitiveDataForm(FlaskForm):
    """Form for submitting sensitive data (will be encrypted)"""
    data_type = StringField('Data Type', validators=[
        DataRequired(),
        Length(max=50)
    ])
    data_value = TextAreaField('Data Value', validators=[
        DataRequired(),
        Length(max=1000)
    ])


# =============================================================================
# Security Middleware
# =============================================================================

@app.after_request
def add_security_headers(response):
    """
    Add security headers to all responses
    
    Security Headers:
    - X-Frame-Options: Prevents clickjacking
    - X-Content-Type-Options: Prevents MIME sniffing
    - X-XSS-Protection: XSS filter for legacy browsers
    - Content-Security-Policy: Restricts resource loading
    - Strict-Transport-Security: Forces HTTPS
    """
    # Prevent clickjacking attacks
    response.headers['X-Frame-Options'] = 'DENY'
    
    # Prevent MIME type sniffing
    response.headers['X-Content-Type-Options'] = 'nosniff'
    
    # XSS Protection (legacy browsers)
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Content Security Policy - restricts resource loading
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "  # Allow inline styles for simplicity
        "img-src 'self' data:; "
        "font-src 'self';"
    )
    
    # Force HTTPS (only in production with HTTPS enabled)
    if request.is_secure:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    
    # Referrer Policy
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    
    return response


@app.before_request
def log_request():
    """Log all requests for security monitoring"""
    if request.endpoint not in ['static']:
        log_security_event(
            'info',
            f'{request.method} {request.path}',
            current_user.username if current_user.is_authenticated else 'anonymous'
        )


# =============================================================================
# Routes
# =============================================================================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    User registration with secure password storage
    
    Security Features:
    - CSRF protection
    - Input validation
    - Password hashing
    - Prevents user enumeration (same error message for existing users)
    """
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Check if user exists (using OR to prevent enumeration timing attacks)
        existing_user = User.query.filter(
            (User.username == form.username.data) | 
            (User.email == form.email.data)
        ).first()
        
        if existing_user:
            # Generic error message to prevent user enumeration
            flash('Registration failed. Please check your information and try again.', 'error')
            log_security_event(
                'warning',
                f'Registration attempt with existing credentials: {form.username.data}'
            )
            return redirect(url_for('register'))
        
        # Create new user with hashed password
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        log_security_event('info', f'New user registered: {user.username}', user.username)
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login with brute force protection
    
    Security Features:
    - Account lockout after failed attempts
    - Session regeneration to prevent fixation
    - Constant-time password comparison
    - Generic error messages to prevent enumeration
    """
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        # Check if account is locked
        if user and user.is_account_locked():
            flash('Account is locked due to too many failed login attempts. Please try again later.', 'error')
            log_security_event('warning', f'Login attempt on locked account: {form.username.data}')
            return redirect(url_for('login'))
        
        # Verify credentials (constant-time comparison via check_password_hash)
        if user and user.check_password(form.password.data):
            # Reset failed attempts on successful login
            user.reset_failed_login()
            
            # Regenerate session to prevent session fixation attacks
            session.clear()
            login_user(user)
            session.permanent = True
            
            log_security_event('info', f'Successful login: {user.username}', user.username)
            flash('Login successful!', 'success')
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):  # Prevent open redirect
                return redirect(next_page)
            return redirect(url_for('dashboard'))
        else:
            # Increment failed attempts
            if user:
                user.increment_failed_login()
            
            # Generic error message to prevent user enumeration
            flash('Invalid credentials. Please try again.', 'error')
            log_security_event('warning', f'Failed login attempt for: {form.username.data}')
    
    return render_template('login.html', form=form)


@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - requires authentication"""
    # Fetch user's encrypted data
    user_data = SensitiveData.query.filter_by(user_id=current_user.id).all()
    
    # Decrypt data for display
    decrypted_data = []
    for item in user_data:
        decrypted_value = item.get_data()
        if decrypted_value:
            decrypted_data.append({
                'id': item.id,
                'type': item.data_type,
                'value': decrypted_value,
                'created': item.created_at
            })
    
    return render_template('dashboard.html', user=current_user, sensitive_data=decrypted_data)


@app.route('/add-sensitive-data', methods=['GET', 'POST'])
@login_required
def add_sensitive_data():
    """Add encrypted sensitive data"""
    form = SensitiveDataForm()
    
    if form.validate_on_submit():
        # Create new encrypted data entry
        sensitive = SensitiveData(
            user_id=current_user.id,
            data_type=form.data_type.data
        )
        sensitive.set_data(form.data_value.data)
        
        db.session.add(sensitive)
        db.session.commit()
        
        log_security_event('info', f'Sensitive data added: {form.data_type.data}', current_user.username)
        flash('Sensitive data stored securely!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_sensitive_data.html', form=form)


@app.route('/logout')
@login_required
def logout():
    """
    User logout with session cleanup
    
    Security: Clears all session data to prevent session reuse
    """
    log_security_event('info', f'User logged out: {current_user.username}', current_user.username)
    logout_user()
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


# =============================================================================
# Error Handlers
# =============================================================================

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    log_security_event('error', f'Server error: {str(e)}')
    return render_template('500.html'), 500


@app.errorhandler(403)
def forbidden(e):
    """Handle 403 errors"""
    log_security_event('warning', f'Forbidden access attempt')
    return render_template('403.html'), 403


# =============================================================================
# Application Entry Point
# =============================================================================

if __name__ == '__main__':
    with app.app_context():
        # Create database tables
        db.create_all()
        print("Database initialized successfully!")
    
    # WARNING: Never use debug=True in production!
    # In production, use a proper WSGI server like Gunicorn
    print("Starting Flask application...")
    print("Access the application at: http://localhost:5000")
    # Use 0.0.0.0 to allow external connections (required for Docker)
    app.run(debug=True, host='0.0.0.0', port=5000)
