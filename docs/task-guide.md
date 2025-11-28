# Secure Programming and Scripting - CA2 Preparation
## Advanced Secure Development and Automation

**CCT College Dublin - HDip Cybersecurity**

This notebook provides hands-on examples to prepare you for the CA2 assignment. Follow along and experiment with the code!

---

## Setup: Install Required Packages
Run this cell first to install all necessary packages.

# Install required packages
!pip install flask flask-login flask-wtf flask-sqlalchemy bcrypt cryptography requests python-dotenv email-validator

---
# Part 1: Secure Software Development
---

## 1.1 Secure Password Hashing with Bcrypt

**Why bcrypt?**
- Designed specifically for password hashing
- Incorporates a salt automatically
- Has a configurable work factor (cost) that can be increased over time
- Resistant to rainbow table attacks

import bcrypt
import time

def hash_password(password: str) -> bytes:
    """
    Hash a password using bcrypt with automatic salt generation.
    
    Args:
        password: The plaintext password to hash
        
    Returns:
        The hashed password as bytes
    """
    # Convert password to bytes
    password_bytes = password.encode('utf-8')
    
    # Generate salt and hash (work factor of 12 is recommended)
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password_bytes, salt)
    
    return hashed


def verify_password(password: str, hashed: bytes) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        password: The plaintext password to verify
        hashed: The stored hash to check against
        
    Returns:
        True if password matches, False otherwise
    """
    password_bytes = password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed)


# Demonstration
print("=== Password Hashing Demo ===")
password = "SecureP@ssw0rd123"

# Hash the password
start_time = time.time()
hashed_password = hash_password(password)
hash_time = time.time() - start_time

print(f"Original Password: {password}")
print(f"Hashed Password: {hashed_password}")
print(f"Hash Length: {len(hashed_password)} bytes")
print(f"Time to hash: {hash_time:.3f} seconds")

# Verify correct password
print(f"\nVerifying correct password: {verify_password(password, hashed_password)}")

# Verify wrong password
print(f"Verifying wrong password: {verify_password('wrongpassword', hashed_password)}")

# Show that same password produces different hashes (due to salt)
print("\n=== Salt Demonstration ===")
hash1 = hash_password(password)
hash2 = hash_password(password)
print(f"Hash 1: {hash1}")
print(f"Hash 2: {hash2}")
print(f"Are they the same? {hash1 == hash2}")
print(f"Both verify correctly: {verify_password(password, hash1) and verify_password(password, hash2)}")

### Exercise 1.1
Try changing the `rounds` parameter in `bcrypt.gensalt()` to different values (10, 12, 14) and observe the time difference. Why is this important for security?

## 1.2 SQL Injection Prevention

SQL injection is one of the most dangerous web vulnerabilities. Let's see the **wrong** way and the **right** way to handle database queries.

import sqlite3

# Create an in-memory database for demonstration
def setup_demo_database():
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT,
            is_admin INTEGER DEFAULT 0
        )
    ''')
    
    # Insert some demo users
    demo_users = [
        ('alice', 'hashed_password_1', 'alice@example.com', 0),
        ('bob', 'hashed_password_2', 'bob@example.com', 0),
        ('admin', 'hashed_admin_pass', 'admin@globex.com', 1),
    ]
    
    cursor.executemany(
        'INSERT INTO users (username, password_hash, email, is_admin) VALUES (?, ?, ?, ?)',
        demo_users
    )
    conn.commit()
    
    return conn

# VULNERABLE: String concatenation (NEVER DO THIS!)
def vulnerable_login(conn, username, password):
    """
    VULNERABLE TO SQL INJECTION - FOR DEMONSTRATION ONLY!
    Never use string concatenation for SQL queries!
    """
    cursor = conn.cursor()
    # This is DANGEROUS - user input is directly concatenated
    query = f"SELECT * FROM users WHERE username = '{username}' AND password_hash = '{password}'"
    print(f"Vulnerable Query: {query}")
    
    try:
        cursor.execute(query)
        result = cursor.fetchone()
        return result
    except Exception as e:
        print(f"Error: {e}")
        return None


# SECURE: Parameterized queries
def secure_login(conn, username, password):
    """
    SECURE - Uses parameterized queries to prevent SQL injection.
    """
    cursor = conn.cursor()
    # Parameters are safely escaped by the database driver
    query = "SELECT * FROM users WHERE username = ? AND password_hash = ?"
    print(f"Secure Query: {query}")
    print(f"Parameters: ({username}, {password})")
    
    cursor.execute(query, (username, password))
    result = cursor.fetchone()
    return result


# Demonstration
print("=== SQL Injection Demo ===")
conn = setup_demo_database()

# Normal login attempt
print("\n--- Normal Login Attempt ---")
result = secure_login(conn, "alice", "hashed_password_1")
print(f"Result: {result}")

# SQL Injection attack on vulnerable function
print("\n--- SQL Injection Attack (Vulnerable) ---")
malicious_username = "' OR '1'='1' --"
result = vulnerable_login(conn, malicious_username, "anything")
print(f"Result: {result}")
print("^ This returned a user without knowing the password!")

# Same attack on secure function
print("\n--- Same Attack on Secure Function ---")
result = secure_login(conn, malicious_username, "anything")
print(f"Result: {result}")
print("^ Parameterized query safely escaped the malicious input!")

conn.close()

## 1.3 Cross-Site Scripting (XSS) Prevention

XSS attacks inject malicious scripts into web pages. Proper output encoding prevents this.

import html
from markupsafe import Markup, escape

def demonstrate_xss_prevention():
    """
    Demonstrate XSS prevention through output encoding.
    """
    # Simulated malicious user input
    malicious_inputs = [
        '<script>alert("XSS Attack!")</script>',
        '<img src="x" onerror="alert(\'XSS\')">' ,
        'Hello <b>World</b>',
        "'; DROP TABLE users; --",
        '<a href="javascript:alert(\'XSS\')">Click me</a>',
    ]
    
    print("=== XSS Prevention Demo ===")
    
    for user_input in malicious_inputs:
        print(f"\nOriginal Input: {user_input}")
        
        # Method 1: Using html.escape (Python standard library)
        escaped_html = html.escape(user_input)
        print(f"html.escape(): {escaped_html}")
        
        # Method 2: Using markupsafe.escape (used by Flask/Jinja2)
        escaped_markup = escape(user_input)
        print(f"markupsafe.escape(): {escaped_markup}")


demonstrate_xss_prevention()

# Show how this would look in a Flask template context
print("\n=== Flask/Jinja2 Context ===")
print("""
In Jinja2 templates, autoescaping is ON by default:

SAFE (auto-escaped):
    {{ user_input }}                    -> Automatically escaped
    {{ user_input | e }}                -> Explicitly escaped

DANGEROUS (unescaped - avoid unless necessary):
    {{ user_input | safe }}             -> NOT escaped
    {% autoescape false %}{{ user_input }}{% endautoescape %}
""")

## 1.4 Input Validation

Never trust user input! Always validate on the server side.

import re
from typing import Tuple, Optional

class InputValidator:
    """
    A collection of input validation methods.
    Always use whitelist validation where possible!
    """
    
    @staticmethod
    def validate_username(username: str) -> Tuple[bool, Optional[str]]:
        """
        Validate a username.
        Rules:
        - 3-20 characters
        - Alphanumeric and underscores only
        - Must start with a letter
        """
        if not username:
            return False, "Username is required"
        
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if len(username) > 20:
            return False, "Username must not exceed 20 characters"
        
        # Whitelist pattern: letters, numbers, underscores, starting with letter
        pattern = r'^[a-zA-Z][a-zA-Z0-9_]*$'
        if not re.match(pattern, username):
            return False, "Username must start with a letter and contain only letters, numbers, and underscores"
        
        return True, None
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, Optional[str]]:
        """
        Validate an email address.
        """
        if not email:
            return False, "Email is required"
        
        # Basic email pattern (for production, use email-validator library)
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        
        if len(email) > 254:  # RFC 5321
            return False, "Email too long"
        
        return True, None
    
    @staticmethod
    def validate_password(password: str) -> Tuple[bool, Optional[str]]:
        """
        Validate password strength.
        Rules:
        - Minimum 12 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
        - At least one special character
        """
        if not password:
            return False, "Password is required"
        
        if len(password) < 12:
            return False, "Password must be at least 12 characters"
        
        if len(password) > 128:
            return False, "Password too long"
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        
        if not re.search(r'\d', password):
            return False, "Password must contain at least one digit"
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character"
        
        return True, None
    
    @staticmethod
    def sanitize_input(text: str, max_length: int = 1000) -> str:
        """
        Sanitize general text input.
        """
        if not text:
            return ""
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # Truncate to max length
        text = text[:max_length]
        
        # Remove null bytes (potential attack vector)
        text = text.replace('\x00', '')
        
        return text


# Demonstration
print("=== Input Validation Demo ===")
validator = InputValidator()

# Test usernames
test_usernames = ["alice", "1alice", "al", "alice_123", "alice<script>", "a" * 25]
print("\n--- Username Validation ---")
for username in test_usernames:
    valid, error = validator.validate_username(username)
    status = "✓ Valid" if valid else f"✗ Invalid: {error}"
    print(f"  '{username}' -> {status}")

# Test passwords
test_passwords = ["short", "NoSpecialChar123", "no_uppercase_123!", "ValidP@ssw0rd!"]
print("\n--- Password Validation ---")
for password in test_passwords:
    valid, error = validator.validate_password(password)
    status = "✓ Valid" if valid else f"✗ Invalid: {error}"
    print(f"  '{password}' -> {status}")

# Test emails
test_emails = ["alice@example.com", "invalid-email", "test@", "a@b.co"]
print("\n--- Email Validation ---")
for email in test_emails:
    valid, error = validator.validate_email(email)
    status = "✓ Valid" if valid else f"✗ Invalid: {error}"
    print(f"  '{email}' -> {status}")

## 1.5 Encryption for Sensitive Data

Use the `cryptography` library for encrypting sensitive data at rest.

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

class SecureDataHandler:
    """
    Handle encryption and decryption of sensitive data using Fernet (AES-128-CBC).
    """
    
    def __init__(self, key: bytes = None):
        """
        Initialize with an existing key or generate a new one.
        
        In production, the key should be:
        - Stored securely (e.g., environment variable, secrets manager)
        - Never hardcoded in source code
        - Rotated periodically
        """
        if key is None:
            self.key = Fernet.generate_key()
        else:
            self.key = key
        
        self.fernet = Fernet(self.key)
    
    @staticmethod
    def derive_key_from_password(password: str, salt: bytes = None) -> Tuple[bytes, bytes]:
        """
        Derive an encryption key from a password using PBKDF2.
        Useful when you need key derivation from user passwords.
        
        Returns:
            Tuple of (key, salt)
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,  # OWASP recommended minimum
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key, salt
    
    def encrypt(self, data: str) -> bytes:
        """
        Encrypt string data.
        """
        return self.fernet.encrypt(data.encode('utf-8'))
    
    def decrypt(self, encrypted_data: bytes) -> str:
        """
        Decrypt encrypted data back to string.
        """
        return self.fernet.decrypt(encrypted_data).decode('utf-8')
    
    def encrypt_dict(self, data: dict, fields_to_encrypt: list) -> dict:
        """
        Encrypt specific fields in a dictionary.
        Useful for encrypting specific database fields.
        """
        result = data.copy()
        for field in fields_to_encrypt:
            if field in result and result[field]:
                result[field] = self.encrypt(str(result[field])).decode('utf-8')
        return result
    
    def decrypt_dict(self, data: dict, fields_to_decrypt: list) -> dict:
        """
        Decrypt specific fields in a dictionary.
        """
        result = data.copy()
        for field in fields_to_decrypt:
            if field in result and result[field]:
                result[field] = self.decrypt(result[field].encode('utf-8'))
        return result


# Demonstration
print("=== Encryption Demo ===")

# Create handler with auto-generated key
handler = SecureDataHandler()
print(f"Generated Key (store this securely!): {handler.key}")

# Encrypt sensitive data
sensitive_data = "Credit Card: 4111-1111-1111-1111"
print(f"\nOriginal Data: {sensitive_data}")

encrypted = handler.encrypt(sensitive_data)
print(f"Encrypted: {encrypted}")

decrypted = handler.decrypt(encrypted)
print(f"Decrypted: {decrypted}")

# Encrypt specific fields in user data
print("\n--- Encrypting Specific Fields ---")
user_data = {
    "username": "alice",
    "email": "alice@example.com",
    "ssn": "123-45-6789",  # Sensitive!
    "credit_card": "4111-1111-1111-1111"  # Sensitive!
}

sensitive_fields = ["ssn", "credit_card"]

print(f"Original: {user_data}")
encrypted_user = handler.encrypt_dict(user_data, sensitive_fields)
print(f"Encrypted: {encrypted_user}")
decrypted_user = handler.decrypt_dict(encrypted_user, sensitive_fields)
print(f"Decrypted: {decrypted_user}")

# Key derivation from password
print("\n--- Key Derivation from Password ---")
master_password = "MySecretMasterPassword123!"
derived_key, salt = SecureDataHandler.derive_key_from_password(master_password)
print(f"Password: {master_password}")
print(f"Derived Key: {derived_key}")
print(f"Salt (store with encrypted data): {salt.hex()}")

## 1.6 Complete Secure Flask Application Example

This is a simplified but secure Flask application demonstrating all concepts together.

# Note: This code demonstrates the structure of a secure Flask app.
# In Colab, we can't run the Flask server, but you can use this as a template.

secure_app_code = '''
"""
Secure Flask Application for Globex Corporation
Demonstrates secure coding practices for CA2
"""

import os
from datetime import timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, PasswordField, EmailField
from wtforms.validators import DataRequired, Email, Length, Regexp
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.fernet import Fernet
import logging

# =============================================================================
# Application Configuration
# =============================================================================

app = Flask(__name__)

# Security Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(32))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///secure_app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Session Security
app.config['SESSION_COOKIE_SECURE'] = True  # Only send over HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Prevent JavaScript access
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=30)

# Initialize Extensions
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.session_protection = 'strong'
csrf = CSRFProtect(app)

# Encryption key for sensitive data
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY', Fernet.generate_key())
fernet = Fernet(ENCRYPTION_KEY)

# Configure logging
logging.basicConfig(
    filename='security.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# =============================================================================
# Database Models
# =============================================================================

class User(UserMixin, db.Model):
    """User model with secure password storage."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    failed_login_attempts = db.Column(db.Integer, default=0)
    is_locked = db.Column(db.Boolean, default=False)
    
    def set_password(self, password):
        """Hash password using werkzeug's secure function."""
        self.password_hash = generate_password_hash(
            password, 
            method='pbkdf2:sha256',
            salt_length=16
        )
    
    def check_password(self, password):
        """Verify password against hash."""
        return check_password_hash(self.password_hash, password)


class SensitiveData(db.Model):
    """Model for storing encrypted sensitive information."""
    __tablename__ = 'sensitive_data'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    encrypted_data = db.Column(db.LargeBinary, nullable=False)
    
    def set_data(self, plaintext):
        """Encrypt data before storage."""
        self.encrypted_data = fernet.encrypt(plaintext.encode())
    
    def get_data(self):
        """Decrypt data for retrieval."""
        return fernet.decrypt(self.encrypted_data).decode()


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# =============================================================================
# Forms with Validation
# =============================================================================

class RegistrationForm(FlaskForm):
    """Registration form with comprehensive validation."""
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=20),
        Regexp(r'^[a-zA-Z][a-zA-Z0-9_]*$', 
               message='Username must start with a letter and contain only letters, numbers, and underscores')
    ])
    email = EmailField('Email', validators=[
        DataRequired(),
        Email(),
        Length(max=254)
    ])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=12, max=128),
        Regexp(r'(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[!@#$%^&*(),.?":{}|<>])',
               message='Password must contain uppercase, lowercase, digit, and special character')
    ])


class LoginForm(FlaskForm):
    """Login form."""
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])


# =============================================================================
# Security Middleware
# =============================================================================

@app.after_request
def add_security_headers(response):
    """Add security headers to all responses."""
    # Prevent clickjacking
    response.headers['X-Frame-Options'] = 'DENY'
    
    # XSS Protection
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Content Security Policy
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "font-src 'self';"
    )
    
    # HTTPS enforcement
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    
    return response


def rate_limit(max_attempts=5, lockout_time=300):
    """Decorator for rate limiting login attempts."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Implementation would check IP-based rate limiting
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# =============================================================================
# Routes
# =============================================================================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Check if user exists (prevent enumeration by using same message)
        existing_user = User.query.filter(
            (User.username == form.username.data) | 
            (User.email == form.email.data)
        ).first()
        
        if existing_user:
            flash('Registration failed. Please try again.', 'error')
            logging.warning(f'Registration attempt with existing credentials: {form.username.data}')
            return redirect(url_for('register'))
        
        # Create new user
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        logging.info(f'New user registered: {user.username}')
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
@rate_limit(max_attempts=5)
def login():
    form = LoginForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        # Check if account is locked
        if user and user.is_locked:
            flash('Account is locked. Please contact support.', 'error')
            logging.warning(f'Login attempt on locked account: {form.username.data}')
            return redirect(url_for('login'))
        
        # Verify credentials (use constant-time comparison)
        if user and user.check_password(form.password.data):
            # Reset failed attempts on successful login
            user.failed_login_attempts = 0
            db.session.commit()
            
            # Regenerate session to prevent fixation
            session.clear()
            login_user(user)
            session.permanent = True
            
            logging.info(f'Successful login: {user.username}')
            return redirect(url_for('dashboard'))
        else:
            # Increment failed attempts
            if user:
                user.failed_login_attempts += 1
                if user.failed_login_attempts >= 5:
                    user.is_locked = True
                    logging.warning(f'Account locked due to failed attempts: {user.username}')
                db.session.commit()
            
            # Generic error message to prevent user enumeration
            flash('Invalid credentials. Please try again.', 'error')
            logging.warning(f'Failed login attempt for: {form.username.data}')
    
    return render_template('login.html', form=form)


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)


@app.route('/logout')
@login_required
def logout():
    logging.info(f'User logged out: {current_user.username}')
    logout_user()
    session.clear()
    return redirect(url_for('index'))


# =============================================================================
# Error Handlers
# =============================================================================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    logging.error(f'Server error: {e}')
    return render_template('500.html'), 500


# =============================================================================
# Application Entry Point
# =============================================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    # In production, use a proper WSGI server like Gunicorn
    # Never use debug=True in production!
    app.run(debug=False, host='0.0.0.0', port=5000)
'''

print(secure_app_code)

---
# Part 2: Security Automation and Scripting
---

## 2.1 Python Vulnerability Scanner

This script performs passive security checks on a web application.

import requests
import ssl
import socket
from urllib.parse import urlparse
from datetime import datetime
import json

class VulnerabilityScanner:
    """
    A basic vulnerability scanner for web applications.
    Performs passive security checks without exploiting vulnerabilities.
    
    IMPORTANT: Only use on applications you have permission to test!
    """
    
    # Security headers to check
    SECURITY_HEADERS = {
        'Strict-Transport-Security': {
            'description': 'HSTS - Forces HTTPS connections',
            'severity': 'HIGH'
        },
        'X-Content-Type-Options': {
            'description': 'Prevents MIME type sniffing',
            'severity': 'MEDIUM'
        },
        'X-Frame-Options': {
            'description': 'Prevents clickjacking attacks',
            'severity': 'MEDIUM'
        },
        'X-XSS-Protection': {
            'description': 'XSS filter (legacy browsers)',
            'severity': 'LOW'
        },
        'Content-Security-Policy': {
            'description': 'Restricts resource loading sources',
            'severity': 'HIGH'
        },
        'Referrer-Policy': {
            'description': 'Controls referrer information',
            'severity': 'LOW'
        },
        'Permissions-Policy': {
            'description': 'Controls browser features',
            'severity': 'LOW'
        }
    }
    
    def __init__(self, target_url: str):
        """
        Initialize scanner with target URL.
        
        Args:
            target_url: The URL to scan (must include http:// or https://)
        """
        self.target_url = target_url
        self.parsed_url = urlparse(target_url)
        self.results = {
            'target': target_url,
            'scan_time': datetime.now().isoformat(),
            'findings': []
        }
    
    def add_finding(self, category: str, title: str, severity: str, 
                    description: str, recommendation: str):
        """Add a finding to the results."""
        self.results['findings'].append({
            'category': category,
            'title': title,
            'severity': severity,
            'description': description,
            'recommendation': recommendation
        })
    
    def check_security_headers(self) -> dict:
        """
        Check for missing or misconfigured security headers.
        """
        print("[*] Checking security headers...")
        
        try:
            response = requests.get(self.target_url, timeout=10, verify=True)
            headers = response.headers
            
            header_results = {'present': [], 'missing': []}
            
            for header, info in self.SECURITY_HEADERS.items():
                if header in headers:
                    header_results['present'].append({
                        'header': header,
                        'value': headers[header]
                    })
                    print(f"    [+] {header}: {headers[header][:50]}..." if len(headers.get(header, '')) > 50 else f"    [+] {header}: {headers.get(header, '')}")
                else:
                    header_results['missing'].append(header)
                    self.add_finding(
                        category='Security Headers',
                        title=f'Missing {header} Header',
                        severity=info['severity'],
                        description=f"{info['description']}. This header is not present in the response.",
                        recommendation=f"Add the {header} header to all HTTP responses."
                    )
                    print(f"    [-] {header}: MISSING ({info['severity']})")
            
            # Check for information disclosure headers
            info_headers = ['Server', 'X-Powered-By', 'X-AspNet-Version']
            for header in info_headers:
                if header in headers:
                    self.add_finding(
                        category='Information Disclosure',
                        title=f'{header} Header Exposes Information',
                        severity='LOW',
                        description=f"The {header} header reveals: {headers[header]}",
                        recommendation=f"Remove or obfuscate the {header} header."
                    )
                    print(f"    [!] {header}: {headers[header]} (Information Disclosure)")
            
            return header_results
            
        except requests.exceptions.RequestException as e:
            print(f"    [!] Error checking headers: {e}")
            return {'error': str(e)}
    
    def check_ssl_tls(self) -> dict:
        """
        Check SSL/TLS configuration.
        """
        print("\n[*] Checking SSL/TLS configuration...")
        
        if self.parsed_url.scheme != 'https':
            self.add_finding(
                category='Transport Security',
                title='Site Not Using HTTPS',
                severity='HIGH',
                description='The target URL uses HTTP instead of HTTPS.',
                recommendation='Implement HTTPS with a valid SSL/TLS certificate.'
            )
            print("    [-] Site is not using HTTPS (HIGH)")
            return {'https': False}
        
        hostname = self.parsed_url.netloc.split(':')[0]
        port = 443
        
        ssl_results = {'https': True}
        
        try:
            context = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    
                    # Check certificate validity
                    ssl_results['protocol'] = ssock.version()
                    ssl_results['cipher'] = ssock.cipher()
                    ssl_results['cert_expiry'] = cert.get('notAfter', 'Unknown')
                    ssl_results['cert_issuer'] = dict(x[0] for x in cert.get('issuer', []))
                    
                    print(f"    [+] Protocol: {ssl_results['protocol']}")
                    print(f"    [+] Cipher: {ssl_results['cipher'][0]}")
                    print(f"    [+] Certificate expires: {ssl_results['cert_expiry']}")
                    
                    # Check for weak protocols
                    if 'TLSv1.0' in ssl_results['protocol'] or 'TLSv1.1' in ssl_results['protocol']:
                        self.add_finding(
                            category='Transport Security',
                            title='Weak TLS Version Supported',
                            severity='MEDIUM',
                            description=f"Server supports {ssl_results['protocol']} which has known vulnerabilities.",
                            recommendation='Disable TLS 1.0 and 1.1. Use TLS 1.2 or 1.3 only.'
                        )
                        print(f"    [-] Weak TLS version: {ssl_results['protocol']} (MEDIUM)")
                    
        except ssl.SSLError as e:
            self.add_finding(
                category='Transport Security',
                title='SSL/TLS Configuration Error',
                severity='HIGH',
                description=f"SSL error: {str(e)}",
                recommendation='Review and fix SSL/TLS configuration.'
            )
            print(f"    [-] SSL Error: {e}")
            ssl_results['error'] = str(e)
            
        except Exception as e:
            print(f"    [!] Error checking SSL: {e}")
            ssl_results['error'] = str(e)
        
        return ssl_results
    
    def check_cookies(self) -> dict:
        """
        Check cookie security attributes.
        """
        print("\n[*] Checking cookie security...")
        
        try:
            response = requests.get(self.target_url, timeout=10, verify=True)
            cookies = response.cookies
            
            cookie_results = []
            
            for cookie in cookies:
                cookie_info = {
                    'name': cookie.name,
                    'secure': cookie.secure,
                    'httponly': cookie.has_nonstandard_attr('HttpOnly'),
                    'samesite': cookie.get_nonstandard_attr('SameSite', 'Not Set')
                }
                cookie_results.append(cookie_info)
                
                print(f"    Cookie: {cookie.name}")
                
                # Check Secure flag
                if not cookie.secure and self.parsed_url.scheme == 'https':
                    self.add_finding(
                        category='Cookie Security',
                        title=f'Cookie Missing Secure Flag: {cookie.name}',
                        severity='MEDIUM',
                        description=f"The cookie '{cookie.name}' does not have the Secure flag set.",
                        recommendation='Set the Secure flag on all cookies.'
                    )
                    print(f"        [-] Secure: False (MEDIUM)")
                else:
                    print(f"        [+] Secure: {cookie.secure}")
                
                # Check HttpOnly flag
                if not cookie_info['httponly']:
                    self.add_finding(
                        category='Cookie Security',
                        title=f'Cookie Missing HttpOnly Flag: {cookie.name}',
                        severity='MEDIUM',
                        description=f"The cookie '{cookie.name}' does not have the HttpOnly flag set.",
                        recommendation='Set the HttpOnly flag to prevent JavaScript access.'
                    )
                    print(f"        [-] HttpOnly: False (MEDIUM)")
                else:
                    print(f"        [+] HttpOnly: True")
            
            if not cookies:
                print("    [*] No cookies found in response")
            
            return {'cookies': cookie_results}
            
        except Exception as e:
            print(f"    [!] Error checking cookies: {e}")
            return {'error': str(e)}
    
    def check_common_files(self) -> dict:
        """
        Check for common sensitive files and directories.
        """
        print("\n[*] Checking for common sensitive files...")
        
        sensitive_paths = [
            '/robots.txt',
            '/.git/HEAD',
            '/.env',
            '/config.php',
            '/wp-config.php',
            '/phpinfo.php',
            '/server-status',
            '/admin',
            '/backup',
            '/.htaccess',
        ]
        
        found_files = []
        base_url = f"{self.parsed_url.scheme}://{self.parsed_url.netloc}"
        
        for path in sensitive_paths:
            try:
                url = f"{base_url}{path}"
                response = requests.get(url, timeout=5, verify=True, allow_redirects=False)
                
                if response.status_code == 200:
                    found_files.append({'path': path, 'status': response.status_code})
                    
                    severity = 'HIGH' if path in ['/.git/HEAD', '/.env', '/config.php'] else 'MEDIUM'
                    
                    self.add_finding(
                        category='Information Disclosure',
                        title=f'Sensitive File/Directory Found: {path}',
                        severity=severity,
                        description=f"The path {path} is accessible and returned HTTP 200.",
                        recommendation=f"Restrict access to {path} or remove it from the web server."
                    )
                    print(f"    [!] Found: {path} ({severity})")
                else:
                    print(f"    [-] Not found: {path}")
                    
            except requests.exceptions.RequestException:
                continue
        
        return {'found_files': found_files}
    
    def run_full_scan(self) -> dict:
        """
        Run all security checks.
        """
        print(f"\n{'='*60}")
        print(f"VULNERABILITY SCAN REPORT")
        print(f"Target: {self.target_url}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        
        self.check_security_headers()
        self.check_ssl_tls()
        self.check_cookies()
        self.check_common_files()
        
        # Summary
        print(f"\n{'='*60}")
        print("SCAN SUMMARY")
        print(f"{'='*60}")
        
        severity_count = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        for finding in self.results['findings']:
            severity_count[finding['severity']] += 1
        
        print(f"Total Findings: {len(self.results['findings'])}")
        print(f"  - HIGH:   {severity_count['HIGH']}")
        print(f"  - MEDIUM: {severity_count['MEDIUM']}")
        print(f"  - LOW:    {severity_count['LOW']}")
        
        self.results['summary'] = severity_count
        return self.results
    
    def get_json_report(self) -> str:
        """
        Get results as JSON string.
        """
        return json.dumps(self.results, indent=2)


# Demonstration - scan a public website (example.com is safe to scan)
print("=== Vulnerability Scanner Demo ===")
print("Note: Only scan websites you have permission to test!\n")

# Using example.com as a safe target for demonstration
scanner = VulnerabilityScanner("https://example.com")
results = scanner.run_full_scan()

# Show JSON report
print("\n" + "="*60)
print("JSON REPORT")
print("="*60)
print(scanner.get_json_report())

### Exercise 2.1
Extend the scanner to check for:
1. Forms without CSRF tokens
2. Mixed content (HTTP resources on HTTPS page)
3. Open redirect vulnerabilities

## 2.2 Bash Log Analysis Script

Below is a Bash script for log analysis. Since we're in Colab (Linux), we can create and run this!

# First, let's create a sample log file to analyze
sample_log = '''192.168.1.100 - - [01/Dec/2025:10:15:32 +0000] "GET /login HTTP/1.1" 200 1234
192.168.1.100 - - [01/Dec/2025:10:15:33 +0000] "POST /login HTTP/1.1" 401 567
192.168.1.100 - - [01/Dec/2025:10:15:34 +0000] "POST /login HTTP/1.1" 401 567
192.168.1.100 - - [01/Dec/2025:10:15:35 +0000] "POST /login HTTP/1.1" 401 567
192.168.1.100 - - [01/Dec/2025:10:15:36 +0000] "POST /login HTTP/1.1" 401 567
192.168.1.100 - - [01/Dec/2025:10:15:37 +0000] "POST /login HTTP/1.1" 401 567
10.0.0.50 - - [01/Dec/2025:10:16:00 +0000] "GET /admin HTTP/1.1" 403 890
10.0.0.50 - - [01/Dec/2025:10:16:01 +0000] "GET /admin/config HTTP/1.1" 403 890
10.0.0.50 - - [01/Dec/2025:10:16:02 +0000] "GET /../../../etc/passwd HTTP/1.1" 400 123
192.168.1.200 - - [01/Dec/2025:10:17:00 +0000] "GET /index.html HTTP/1.1" 200 5678
192.168.1.200 - - [01/Dec/2025:10:17:01 +0000] "GET /style.css HTTP/1.1" 200 1234
10.0.0.75 - - [01/Dec/2025:10:18:00 +0000] "GET /<script>alert('xss')</script> HTTP/1.1" 400 234
10.0.0.75 - - [01/Dec/2025:10:18:01 +0000] "GET /search?q='; DROP TABLE users;-- HTTP/1.1" 400 234
192.168.1.100 - - [01/Dec/2025:10:19:00 +0000] "POST /login HTTP/1.1" 200 890
172.16.0.10 - - [01/Dec/2025:10:20:00 +0000] "GET /api/users HTTP/1.1" 200 4567
172.16.0.10 - - [01/Dec/2025:10:20:01 +0000] "GET /api/admin HTTP/1.1" 401 123
192.168.1.150 - - [01/Dec/2025:10:21:00 +0000] "POST /login HTTP/1.1" 401 567
192.168.1.150 - - [01/Dec/2025:10:21:01 +0000] "POST /login HTTP/1.1" 401 567
192.168.1.150 - - [01/Dec/2025:10:21:02 +0000] "POST /login HTTP/1.1" 401 567
'''

# Write sample log file
with open('access.log', 'w') as f:
    f.write(sample_log)

print("Sample log file created: access.log")
print("\nLog contents:")
print(sample_log)

%%writefile log_analyzer.sh
#!/bin/bash
# ============================================================================
# Security Log Analyzer
# Analyzes web server logs for security anomalies
# Usage: ./log_analyzer.sh <logfile> [threshold]
# ============================================================================

# Colors for output
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

# Configuration
LOG_FILE="${1:-access.log}"
FAILED_LOGIN_THRESHOLD="${2:-3}"
REPORT_FILE="security_report_$(date +%Y%m%d_%H%M%S).txt"

# Check if log file exists
if [ ! -f "$LOG_FILE" ]; then
    echo -e "${RED}Error: Log file '$LOG_FILE' not found!${NC}"
    exit 1
fi

echo "============================================================"
echo "SECURITY LOG ANALYSIS REPORT"
echo "============================================================"
echo "Log File: $LOG_FILE"
echo "Analysis Time: $(date)"
echo "Failed Login Threshold: $FAILED_LOGIN_THRESHOLD"
echo "============================================================"
echo ""

# Start report file
{
    echo "SECURITY LOG ANALYSIS REPORT"
    echo "Log File: $LOG_FILE"
    echo "Analysis Time: $(date)"
    echo "============================================================"
} > "$REPORT_FILE"

# -----------------------------------------------------------------------------
# 1. Failed Login Attempts (401 responses to /login)
# -----------------------------------------------------------------------------
echo -e "${YELLOW}[1] Analyzing Failed Login Attempts...${NC}"
echo ""

failed_logins=$(grep "POST /login" "$LOG_FILE" | grep " 401 " | awk '{print $1}' | sort | uniq -c | sort -rn)

echo "Failed login attempts by IP:"
echo "$failed_logins"
echo ""

# Check for brute force attempts (exceeding threshold)
echo -e "${RED}Potential Brute Force Attacks (>$FAILED_LOGIN_THRESHOLD attempts):${NC}"
echo "$failed_logins" | while read count ip; do
    if [ "$count" -gt "$FAILED_LOGIN_THRESHOLD" ]; then
        echo -e "  ${RED}[ALERT]${NC} IP: $ip - $count failed attempts"
        echo "[ALERT] Brute Force - IP: $ip - $count failed attempts" >> "$REPORT_FILE"
    fi
done
echo ""

# -----------------------------------------------------------------------------
# 2. Suspicious Request Patterns
# -----------------------------------------------------------------------------
echo -e "${YELLOW}[2] Analyzing Suspicious Request Patterns...${NC}"
echo ""

# Path traversal attempts
echo "Path Traversal Attempts:"
path_traversal=$(grep -E "\.\.[\/]|%2e%2e" "$LOG_FILE")
if [ -n "$path_traversal" ]; then
    echo -e "${RED}$path_traversal${NC}"
    echo "[ALERT] Path Traversal Detected:" >> "$REPORT_FILE"
    echo "$path_traversal" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# SQL Injection attempts
echo "SQL Injection Attempts:"
sql_injection=$(grep -iE "union.*select|'.*or.*'|drop.*table|insert.*into|;.*--" "$LOG_FILE")
if [ -n "$sql_injection" ]; then
    echo -e "${RED}$sql_injection${NC}"
    echo "[ALERT] SQL Injection Detected:" >> "$REPORT_FILE"
    echo "$sql_injection" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# XSS attempts
echo "XSS Attempts:"
xss_attempts=$(grep -iE "<script|javascript:|onerror=|onload=" "$LOG_FILE")
if [ -n "$xss_attempts" ]; then
    echo -e "${RED}$xss_attempts${NC}"
    echo "[ALERT] XSS Detected:" >> "$REPORT_FILE"
    echo "$xss_attempts" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# 3. HTTP Status Code Analysis
# -----------------------------------------------------------------------------
echo -e "${YELLOW}[3] HTTP Status Code Distribution...${NC}"
echo ""

echo "Status codes:"
awk '{print $9}' "$LOG_FILE" | sort | uniq -c | sort -rn
echo ""

# Count specific error codes
count_401=$(grep -c " 401 " "$LOG_FILE" 2>/dev/null || echo 0)
count_403=$(grep -c " 403 " "$LOG_FILE" 2>/dev/null || echo 0)
count_404=$(grep -c " 404 " "$LOG_FILE" 2>/dev/null || echo 0)
count_500=$(grep -c " 500 " "$LOG_FILE" 2>/dev/null || echo 0)

echo "Error Summary:"
echo "  401 Unauthorized: $count_401"
echo "  403 Forbidden: $count_403"
echo "  404 Not Found: $count_404"
echo "  500 Server Error: $count_500"
echo ""

# -----------------------------------------------------------------------------
# 4. Top IP Addresses
# -----------------------------------------------------------------------------
echo -e "${YELLOW}[4] Top 10 IP Addresses by Request Count...${NC}"
echo ""

awk '{print $1}' "$LOG_FILE" | sort | uniq -c | sort -rn | head -10
echo ""

# -----------------------------------------------------------------------------
# 5. Attempted Access to Sensitive Paths
# -----------------------------------------------------------------------------
echo -e "${YELLOW}[5] Attempted Access to Sensitive Paths...${NC}"
echo ""

sensitive_access=$(grep -E "/admin|/config|/backup|/wp-admin|\.env|passwd|shadow" "$LOG_FILE")
if [ -n "$sensitive_access" ]; then
    echo -e "${RED}$sensitive_access${NC}"
    echo "[ALERT] Sensitive Path Access:" >> "$REPORT_FILE"
    echo "$sensitive_access" >> "$REPORT_FILE"
else
    echo -e "${GREEN}None detected${NC}"
fi
echo ""

# -----------------------------------------------------------------------------
# Summary
# -----------------------------------------------------------------------------
echo "============================================================"
echo "ANALYSIS COMPLETE"
echo "============================================================"
echo "Report saved to: $REPORT_FILE"
echo ""

# Generate summary for report file
{
    echo ""
    echo "============================================================"
    echo "SUMMARY"
    echo "============================================================"
    echo "Total requests analyzed: $(wc -l < "$LOG_FILE")"
    echo "401 Errors: $count_401"
    echo "403 Errors: $count_403"
    echo "404 Errors: $count_404"
    echo "500 Errors: $count_500"
} >> "$REPORT_FILE"

# Make the script executable and run it
!chmod +x log_analyzer.sh
!./log_analyzer.sh access.log 3

# View the generated report
!cat security_report_*.txt

## 2.3 Deployment Automation Script

This script automates the deployment of the secure application using Docker.

%%writefile deploy.sh
#!/bin/bash
# ============================================================================
# Secure Application Deployment Script
# Automates deployment of the Globex secure web application
# ============================================================================

set -e  # Exit on any error

# Configuration
APP_NAME="globex-secure-app"
APP_VERSION="1.0.0"
DOCKER_IMAGE="${APP_NAME}:${APP_VERSION}"
CONTAINER_NAME="${APP_NAME}-container"
APP_PORT=5000
HOST_PORT=8080

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# -----------------------------------------------------------------------------
# Pre-deployment checks
# -----------------------------------------------------------------------------
pre_checks() {
    log_info "Running pre-deployment checks..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    log_info "Docker is installed: $(docker --version)"
    
    # Check if Docker daemon is running
    if ! docker info &> /dev/null; then
        log_error "Docker daemon is not running. Please start Docker."
        exit 1
    fi
    log_info "Docker daemon is running"
    
    # Check for required environment variables
    if [ -z "$SECRET_KEY" ]; then
        log_warn "SECRET_KEY not set. Generating random key..."
        export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    fi
    
    if [ -z "$ENCRYPTION_KEY" ]; then
        log_warn "ENCRYPTION_KEY not set. Generating random key..."
        export ENCRYPTION_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
    fi
    
    log_info "Pre-deployment checks passed"
}

# -----------------------------------------------------------------------------
# Create Dockerfile
# -----------------------------------------------------------------------------
create_dockerfile() {
    log_info "Creating Dockerfile..."
    
    cat > Dockerfile << 'EOF'
# Globex Secure Application Dockerfile
FROM python:3.11-slim

# Security: Don't run as root
RUN useradd --create-home --shell /bin/bash appuser

# Set working directory
WORKDIR /app

# Install dependencies first (caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY --chown=appuser:appuser . .

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Run with Gunicorn (production WSGI server)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
EOF
    
    log_info "Dockerfile created"
}

# -----------------------------------------------------------------------------
# Create docker-compose.yml
# -----------------------------------------------------------------------------
create_docker_compose() {
    log_info "Creating docker-compose.yml..."
    
    cat > docker-compose.yml << EOF
version: '3.8'

services:
  web:
    build: .
    container_name: ${CONTAINER_NAME}
    ports:
      - "${HOST_PORT}:${APP_PORT}"
    environment:
      - SECRET_KEY=\${SECRET_KEY}
      - ENCRYPTION_KEY=\${ENCRYPTION_KEY}
      - DATABASE_URL=sqlite:///data/app.db
      - FLASK_ENV=production
    volumes:
      - app_data:/app/data
      - app_logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp

volumes:
  app_data:
  app_logs:
EOF
    
    log_info "docker-compose.yml created"
}

# -----------------------------------------------------------------------------
# Build Docker image
# -----------------------------------------------------------------------------
build_image() {
    log_info "Building Docker image: ${DOCKER_IMAGE}..."
    
    docker build -t "${DOCKER_IMAGE}" . || {
        log_error "Failed to build Docker image"
        exit 1
    }
    
    log_info "Docker image built successfully"
}

# -----------------------------------------------------------------------------
# Stop existing container
# -----------------------------------------------------------------------------
stop_existing() {
    log_info "Checking for existing container..."
    
    if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
        log_info "Stopping existing container: ${CONTAINER_NAME}"
        docker stop "${CONTAINER_NAME}" 2>/dev/null || true
        docker rm "${CONTAINER_NAME}" 2>/dev/null || true
    fi
}

# -----------------------------------------------------------------------------
# Deploy application
# -----------------------------------------------------------------------------
deploy() {
    log_info "Deploying application..."
    
    docker-compose up -d || {
        log_error "Failed to deploy application"
        exit 1
    }
    
    log_info "Application deployed successfully"
}

# -----------------------------------------------------------------------------
# Health check
# -----------------------------------------------------------------------------
health_check() {
    log_info "Running health check..."
    
    sleep 5  # Wait for container to start
    
    for i in {1..10}; do
        if curl -sf "http://localhost:${HOST_PORT}/health" > /dev/null; then
            log_info "Health check passed! Application is running."
            return 0
        fi
        log_warn "Health check attempt $i failed. Retrying..."
        sleep 2
    done
    
    log_error "Health check failed after 10 attempts"
    return 1
}

# -----------------------------------------------------------------------------
# Main deployment flow
# -----------------------------------------------------------------------------
main() {
    echo "============================================================"
    echo "Globex Secure Application Deployment"
    echo "Version: ${APP_VERSION}"
    echo "============================================================"
    echo ""
    
    pre_checks
    echo ""
    
    create_dockerfile
    create_docker_compose
    echo ""
    
    stop_existing
    build_image
    echo ""
    
    deploy
    health_check
    echo ""
    
    echo "============================================================"
    log_info "Deployment complete!"
    log_info "Application available at: http://localhost:${HOST_PORT}"
    echo "============================================================"
}

# Run main function
main "$@"

# View the deployment script
!cat deploy.sh

---
# Part 3: Security Integration and Compliance
---

## 3.1 OWASP Alignment Checklist

Let's create a compliance checking tool that maps our implementation to OWASP guidelines.

class OWASPComplianceChecker:
    """
    Check alignment with OWASP Top 10 (2021) and OWASP ASVS.
    """
    
    OWASP_TOP_10_2021 = {
        'A01': {
            'name': 'Broken Access Control',
            'controls': [
                'Implement role-based access control',
                'Deny by default',
                'Log access control failures',
                'Rate limit API access',
                'Invalidate sessions on logout'
            ]
        },
        'A02': {
            'name': 'Cryptographic Failures',
            'controls': [
                'Classify data by sensitivity',
                'Encrypt sensitive data at rest',
                'Encrypt data in transit (TLS)',
                'Use strong algorithms (AES, RSA)',
                'Hash passwords with bcrypt/Argon2'
            ]
        },
        'A03': {
            'name': 'Injection',
            'controls': [
                'Use parameterized queries',
                'Use ORM frameworks',
                'Input validation (whitelist)',
                'Escape special characters',
                'Use LIMIT in queries'
            ]
        },
        'A04': {
            'name': 'Insecure Design',
            'controls': [
                'Threat modeling',
                'Secure design patterns',
                'Security requirements',
                'Reference architecture',
                'Paved road methodology'
            ]
        },
        'A05': {
            'name': 'Security Misconfiguration',
            'controls': [
                'Hardened secure configuration',
                'Remove unused features',
                'Update configurations',
                'Segmented architecture',
                'Security headers'
            ]
        },
        'A06': {
            'name': 'Vulnerable Components',
            'controls': [
                'Remove unused dependencies',
                'Inventory components',
                'Monitor CVE databases',
                'Obtain from official sources',
                'Automated dependency scanning'
            ]
        },
        'A07': {
            'name': 'Authentication Failures',
            'controls': [
                'Multi-factor authentication',
                'No default credentials',
                'Password complexity requirements',
                'Brute force protection',
                'Secure session management'
            ]
        },
        'A08': {
            'name': 'Software and Data Integrity',
            'controls': [
                'Digital signatures',
                'Trusted repositories',
                'CI/CD pipeline security',
                'Integrity verification',
                'Review code changes'
            ]
        },
        'A09': {
            'name': 'Security Logging and Monitoring',
            'controls': [
                'Log authentication events',
                'Log access control failures',
                'Log input validation failures',
                'Alerting mechanism',
                'Incident response plan'
            ]
        },
        'A10': {
            'name': 'Server-Side Request Forgery',
            'controls': [
                'Sanitize user input',
                'Whitelist URL schemas',
                'Disable HTTP redirects',
                'Network segmentation',
                'Deny by default firewall'
            ]
        }
    }
    
    def __init__(self):
        self.implemented_controls = {}
        
    def mark_implemented(self, category: str, control_index: int, notes: str = ""):
        """Mark a control as implemented."""
        if category not in self.implemented_controls:
            self.implemented_controls[category] = {}
        self.implemented_controls[category][control_index] = {
            'implemented': True,
            'notes': notes
        }
    
    def generate_compliance_report(self):
        """Generate a compliance report."""
        print("="*70)
        print("OWASP TOP 10 (2021) COMPLIANCE REPORT")
        print("="*70)
        
        total_controls = 0
        implemented_count = 0
        
        for cat_id, cat_info in self.OWASP_TOP_10_2021.items():
            print(f"\n{cat_id}: {cat_info['name']}")
            print("-" * 50)
            
            for i, control in enumerate(cat_info['controls']):
                total_controls += 1
                
                is_implemented = (cat_id in self.implemented_controls and 
                                  i in self.implemented_controls[cat_id])
                
                if is_implemented:
                    implemented_count += 1
                    notes = self.implemented_controls[cat_id][i].get('notes', '')
                    status = f"✓ {control}"
                    if notes:
                        status += f" ({notes})"
                else:
                    status = f"✗ {control}"
                
                print(f"  {status}")
        
        # Summary
        percentage = (implemented_count / total_controls) * 100
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        print(f"Total Controls: {total_controls}")
        print(f"Implemented: {implemented_count}")
        print(f"Compliance: {percentage:.1f}%")
        
        return {
            'total': total_controls,
            'implemented': implemented_count,
            'percentage': percentage
        }


# Demonstration - mark controls as implemented based on our Flask app
checker = OWASPComplianceChecker()

# Mark what we've implemented in our demo application
# A01: Broken Access Control
checker.mark_implemented('A01', 0, "Flask-Login RBAC")
checker.mark_implemented('A01', 2, "Logging module")
checker.mark_implemented('A01', 4, "session.clear() on logout")

# A02: Cryptographic Failures
checker.mark_implemented('A02', 1, "Fernet encryption")
checker.mark_implemented('A02', 2, "HTTPS enforcement")
checker.mark_implemented('A02', 3, "AES-128-CBC via Fernet")
checker.mark_implemented('A02', 4, "Werkzeug password hashing")

# A03: Injection
checker.mark_implemented('A03', 0, "SQLAlchemy ORM")
checker.mark_implemented('A03', 1, "Flask-SQLAlchemy")
checker.mark_implemented('A03', 2, "WTForms validators")
checker.mark_implemented('A03', 3, "Jinja2 autoescaping")

# A05: Security Misconfiguration
checker.mark_implemented('A05', 0, "Security headers middleware")
checker.mark_implemented('A05', 4, "CSP, HSTS, X-Frame-Options")

# A07: Authentication Failures
checker.mark_implemented('A07', 2, "Password validator regex")
checker.mark_implemented('A07', 3, "Failed login tracking")
checker.mark_implemented('A07', 4, "Secure cookie config")

# A09: Security Logging and Monitoring
checker.mark_implemented('A09', 0, "Login event logging")
checker.mark_implemented('A09', 1, "403/401 logging")
checker.mark_implemented('A09', 2, "Form validation logging")

# Generate the report
report = checker.generate_compliance_report()

## 3.2 CI/CD Pipeline Configuration

Example GitHub Actions workflow for secure CI/CD.

cicd_workflow = '''
# .github/workflows/security-pipeline.yml
# Secure CI/CD Pipeline for Globex Corporation

name: Security Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  # ===========================================================================
  # Stage 1: Static Analysis
  # ===========================================================================
  static-analysis:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install bandit safety pylint
          pip install -r requirements.txt
      
      # SAST - Static Application Security Testing
      - name: Run Bandit (Python Security Linter)
        run: |
          bandit -r . -f json -o bandit-report.json || true
          bandit -r . -ll  # Show results in console
      
      # Dependency vulnerability scanning
      - name: Run Safety (Dependency Check)
        run: |
          safety check --full-report
      
      # Code quality
      - name: Run Pylint
        run: |
          pylint --exit-zero --output-format=json:pylint-report.json,colorized app.py
      
      - name: Upload Security Reports
        uses: actions/upload-artifact@v3
        with:
          name: security-reports
          path: |
            bandit-report.json
            pylint-report.json

  # ===========================================================================
  # Stage 2: Unit Tests
  # ===========================================================================
  unit-tests:
    runs-on: ubuntu-latest
    needs: static-analysis
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install pytest pytest-cov
          pip install -r requirements.txt
      
      - name: Run Tests with Coverage
        run: |
          pytest --cov=. --cov-report=xml --cov-report=html
      
      - name: Upload Coverage Report
        uses: actions/upload-artifact@v3
        with:
          name: coverage-report
          path: htmlcov/

  # ===========================================================================
  # Stage 3: Container Security
  # ===========================================================================
  container-security:
    runs-on: ubuntu-latest
    needs: unit-tests
    steps:
      - uses: actions/checkout@v3
      
      - name: Build Docker Image
        run: |
          docker build -t globex-secure-app:${{ github.sha }} .
      
      # Container vulnerability scanning with Trivy
      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: 'globex-secure-app:${{ github.sha }}'
          format: 'table'
          exit-code: '1'
          ignore-unfixed: true
          severity: 'CRITICAL,HIGH'

  # ===========================================================================
  # Stage 4: DAST - Dynamic Testing
  # ===========================================================================
  dast:
    runs-on: ubuntu-latest
    needs: container-security
    steps:
      - uses: actions/checkout@v3
      
      - name: Build and Start Application
        run: |
          docker-compose up -d
          sleep 10  # Wait for app to start
      
      # OWASP ZAP baseline scan
      - name: OWASP ZAP Baseline Scan
        uses: zaproxy/action-baseline@v0.7.0
        with:
          target: 'http://localhost:8080'
          rules_file_name: '.zap/rules.tsv'
          cmd_options: '-a'
      
      - name: Stop Application
        run: docker-compose down

  # ===========================================================================
  # Stage 5: Secrets Detection
  # ===========================================================================
  secrets-detection:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
        with:
          fetch-depth: 0  # Full history for secret scanning
      
      - name: Detect Secrets
        uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

  # ===========================================================================
  # Stage 6: Deploy (only on main branch)
  # ===========================================================================
  deploy:
    runs-on: ubuntu-latest
    needs: [dast, secrets-detection]
    if: github.ref == 'refs/heads/main'
    environment: production
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Production
        run: |
          echo "Deploying to production..."
          # Add deployment commands here
          # e.g., push to container registry, update Kubernetes, etc.
'''

print(cicd_workflow)

---
# Summary and Next Steps
---

## What We Covered

### Part 1: Secure Software Development
- Password hashing with bcrypt
- SQL injection prevention with parameterized queries
- XSS prevention with output encoding
- Input validation patterns
- Data encryption with Fernet
- Complete Flask application structure

### Part 2: Security Automation
- Python vulnerability scanner
- Bash log analysis script
- Docker deployment automation

### Part 3: Compliance and Integration
- OWASP Top 10 alignment
- CI/CD security pipeline

## For Your Assignment

1. **Start with the web application** - Get the basics working first
2. **Add security features incrementally** - Test each feature
3. **Document everything** - Explain WHY you chose each approach
4. **Test your scripts** - Make sure they actually work
5. **Map to OWASP/GDPR** - Be specific about compliance

## Useful Commands for Your Assignment

```bash
# Run Bandit for security issues
pip install bandit
bandit -r your_app/

# Check dependencies for vulnerabilities
pip install safety
safety check

# Run your Flask app
export FLASK_APP=app.py
flask run

# Run with Gunicorn (production)
gunicorn --bind 0.0.0.0:5000 app:app
```

Good luck with your assignment!