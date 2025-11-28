# Security Documentation - Globex Secure Application
## CCT College Dublin - Secure Programming CA2

**Student:** [Your Name]  
**Date:** November 2025  
**Module:** Secure Programming and Scripting

---

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Secure Authentication and Session Management](#secure-authentication-and-session-management)
3. [Protection Against Common Vulnerabilities](#protection-against-common-vulnerabilities)
4. [Input Validation and Output Encoding](#input-validation-and-output-encoding)
5. [Encryption for Sensitive Data](#encryption-for-sensitive-data)
6. [Security Libraries and Frameworks](#security-libraries-and-frameworks)
7. [Code Examples and Implementation](#code-examples-and-implementation)
8. [Testing and Verification](#testing-and-verification)

---

## Executive Summary

This document provides comprehensive documentation of the security measures implemented in the Globex Secure Web Application. The application demonstrates industry-standard secure coding practices including secure authentication, protection against OWASP Top 10 vulnerabilities, comprehensive input validation, and encryption of sensitive data at rest.

### Key Security Features
- **Authentication:** PBKDF2-SHA256 password hashing with 260,000 iterations
- **Session Management:** Secure cookies with HttpOnly, Secure, and SameSite attributes
- **SQL Injection Prevention:** Parameterized queries via SQLAlchemy ORM
- **XSS Prevention:** Automatic output escaping via Jinja2 templates
- **CSRF Protection:** Token-based protection on all forms via Flask-WTF
- **Data Encryption:** Fernet (AES-128-CBC + HMAC) for sensitive data at rest
- **Security Headers:** Comprehensive HTTP security headers
- **Account Protection:** Brute force protection with account lockout

---

## Secure Authentication and Session Management

### 1. Password Hashing

**Implementation:** PBKDF2-SHA256 with automatic salt generation

**Code Location:** `app.py` - User model

```python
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
```

**Security Justification:**
- **PBKDF2-SHA256** is a NIST-approved key derivation function specifically designed for password hashing
- **260,000 iterations** provides strong protection against brute force attacks
- **Automatic salt generation** prevents rainbow table attacks
- **Constant-time comparison** prevents timing attacks during password verification
- **16-byte salt** provides sufficient entropy for uniqueness

**Alternative Considered:** Bcrypt was considered but PBKDF2-SHA256 was chosen for:
- NIST approval and FIPS compliance
- Native Python support via Werkzeug
- Configurable iteration count for future-proofing

### 2. Session Security

**Implementation:** Secure session cookies with multiple protection layers

**Code Location:** `app.py` - Application configuration

```python
# Session Security - Critical for preventing session hijacking
app.config['SESSION_COOKIE_SECURE'] = True  # Only send cookies over HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Prevent JavaScript access
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=30)
```

**Security Measures:**

| Attribute | Purpose | Implementation |
|-----------|---------|----------------|
| `Secure` | Ensures cookies only sent over HTTPS | Prevents interception over HTTP |
| `HttpOnly` | Prevents JavaScript access to cookies | Mitigates XSS-based session theft |
| `SameSite=Lax` | Restricts cross-site cookie sending | Prevents CSRF attacks |
| `30-minute lifetime` | Limits session exposure window | Reduces risk of session hijacking |

**Session Regeneration:**

```python
# Regenerate session to prevent session fixation attacks
session.clear()
login_user(user)
session.permanent = True
```

**Security Justification:**
- Session regeneration on login prevents session fixation attacks
- Short session lifetime reduces exposure window
- Strong session protection mode detects session hijacking attempts

### 3. Account Lockout Mechanism

**Implementation:** Brute force protection with configurable lockout

**Code Location:** `app.py` - User model

```python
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
```

**Security Features:**
- **Configurable threshold:** Default 5 failed attempts (OWASP recommendation)
- **Time-based lockout:** 5-minute default lockout period
- **Automatic unlock:** Account automatically unlocks after lockout period
- **Security logging:** All lockout events are logged for monitoring

**Protection Against:**
- Brute force password attacks
- Credential stuffing attacks
- Automated login attempts

---

## Protection Against Common Vulnerabilities

### 1. SQL Injection Prevention

**Implementation:** Parameterized queries via SQLAlchemy ORM

**Vulnerable Code Example (NEVER USE):**
```python
# DANGEROUS - String concatenation
query = f"SELECT * FROM users WHERE username = '{username}'"
cursor.execute(query)
```

**Secure Implementation:**
```python
# SECURE - SQLAlchemy ORM with parameterized queries
user = User.query.filter_by(username=form.username.data).first()

# Or with multiple conditions
existing_user = User.query.filter(
    (User.username == form.username.data) | 
    (User.email == form.email.data)
).first()
```

**Security Justification:**
- SQLAlchemy automatically escapes all user input
- Parameterized queries separate SQL code from data
- ORM prevents direct SQL manipulation
- No possibility of SQL injection through user input

**Attack Prevention Example:**
```python
# Malicious input: "admin' OR '1'='1' --"
# With string concatenation: SELECT * FROM users WHERE username = 'admin' OR '1'='1' --'
# Result: Returns all users (VULNERABLE)

# With SQLAlchemy ORM: 
# Input is treated as literal string 'admin\' OR \'1\'=\'1\' --'
# Result: No match found (SECURE)
```

### 2. Cross-Site Scripting (XSS) Prevention

**Implementation:** Automatic output escaping via Jinja2

**Code Location:** All HTML templates

**Jinja2 Auto-Escaping:**
```html
<!-- SECURE - Automatically escaped -->
<p>Welcome, {{ user.username }}!</p>

<!-- If username is: <script>alert('XSS')</script> -->
<!-- Rendered as: Welcome, &lt;script&gt;alert('XSS')&lt;/script&gt;! -->
```

**Manual Escaping (when needed):**
```html
<!-- Explicit escaping -->
{{ user_input | e }}

<!-- DANGEROUS - Only use for trusted content -->
{{ trusted_html | safe }}
```

**Content Security Policy:**
```python
response.headers['Content-Security-Policy'] = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "font-src 'self';"
)
```

**Security Justification:**
- Jinja2 auto-escaping is enabled by default
- All user input is HTML-escaped before rendering
- CSP provides defense-in-depth against XSS
- Restricts script execution to same-origin only

### 3. Cross-Site Request Forgery (CSRF) Prevention

**Implementation:** Token-based CSRF protection via Flask-WTF

**Code Location:** `app.py` and all form templates

**Application Setup:**
```python
from flask_wtf import CSRFProtect

csrf = CSRFProtect(app)
```

**Form Implementation:**
```html
<form method="POST" action="{{ url_for('login') }}">
    {{ form.hidden_tag() }}  <!-- CSRF Token -->
    
    <!-- Form fields -->
</form>
```

**How It Works:**
1. Server generates unique CSRF token for each session
2. Token embedded in all forms as hidden field
3. On form submission, server validates token
4. Request rejected if token missing or invalid

**Security Justification:**
- Prevents unauthorized actions on behalf of authenticated users
- Token tied to user session
- Synchronizer token pattern (OWASP recommended)
- Automatic validation by Flask-WTF

### 4. Clickjacking Prevention

**Implementation:** X-Frame-Options header

**Code Location:** `app.py` - Security middleware

```python
response.headers['X-Frame-Options'] = 'DENY'
```

**Security Justification:**
- Prevents application from being embedded in iframes
- Protects against UI redress attacks
- DENY policy provides strongest protection

---

## Input Validation and Output Encoding

### 1. Server-Side Input Validation

**Implementation:** WTForms validators with custom validation

**Code Location:** `app.py` - Form classes

**Username Validation:**
```python
username = StringField('Username', validators=[
    DataRequired(message='Username is required'),
    Length(min=3, max=20, message='Username must be 3-20 characters'),
    Regexp(
        r'^[a-zA-Z][a-zA-Z0-9_]*$', 
        message='Username must start with letter and contain only letters, numbers, underscores'
    )
])
```

**Password Validation:**
```python
def validate_password(self, field):
    """Custom password strength validation"""
    password = field.data
    
    if not any(c.isupper() for c in password):
        raise ValidationError('Password must contain uppercase letter')
    
    if not any(c.islower() for c in password):
        raise ValidationError('Password must contain lowercase letter')
    
    if not any(c.isdigit() for c in password):
        raise ValidationError('Password must contain digit')
    
    if not any(c in '!@#$%^&*(),.?":{}|<>' for c in password):
        raise ValidationError('Password must contain special character')
```

**Email Validation:**
```python
email = EmailField('Email', validators=[
    DataRequired(message='Email is required'),
    Email(message='Invalid email format'),
    Length(max=254, message='Email too long')
])
```

**Security Justification:**
- **Whitelist validation:** Only allows specific characters (most secure approach)
- **Server-side validation:** Cannot be bypassed by client manipulation
- **Length restrictions:** Prevents buffer overflow and DoS attacks
- **Format validation:** Ensures data integrity
- **Strong password policy:** Enforces NIST password guidelines

### 2. Output Encoding

**Implementation:** Automatic HTML escaping via Jinja2

All user-generated content is automatically escaped:
- User names
- Email addresses
- Sensitive data values
- Error messages
- Flash messages

**Example:**
```html
<!-- User input: <script>alert('XSS')</script> -->
<!-- Rendered output: &lt;script&gt;alert('XSS')&lt;/script&gt; -->
```

---

## Encryption for Sensitive Data

### 1. Fernet Encryption Implementation

**Algorithm:** Fernet (AES-128-CBC + HMAC-SHA256)

**Code Location:** `app.py` - SensitiveData model

**Encryption Setup:**
```python
from cryptography.fernet import Fernet

# Key generation (done once, stored in environment)
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY')
if not ENCRYPTION_KEY:
    ENCRYPTION_KEY = Fernet.generate_key()

fernet = Fernet(ENCRYPTION_KEY)
```

**Data Encryption:**
```python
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
```

**Security Features:**

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| **Symmetric Encryption** | AES-128-CBC | Fast, secure encryption |
| **Authentication** | HMAC-SHA256 | Prevents tampering |
| **Timestamp** | Included in ciphertext | Enables expiration |
| **IV Generation** | Automatic per message | Prevents pattern analysis |

**Security Justification:**
- **Fernet specification:** Designed by cryptography experts
- **Authenticated encryption:** Prevents tampering and forgery
- **Automatic IV:** Ensures unique encryption for identical plaintexts
- **No padding oracle:** Uses HMAC for authentication
- **Simple API:** Reduces implementation errors

### 2. Key Management

**Current Implementation:**
```python
# Environment variable storage
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY')
```

**Production Recommendations:**
1. **AWS Secrets Manager** - For cloud deployments
2. **HashiCorp Vault** - For enterprise environments
3. **Azure Key Vault** - For Microsoft Azure
4. **Hardware Security Module (HSM)** - For highest security

**Key Rotation Strategy:**
1. Generate new encryption key
2. Decrypt all data with old key
3. Re-encrypt with new key
4. Update environment variable
5. Securely delete old key

---

## Security Libraries and Frameworks

### 1. Flask Framework

**Version:** 3.0.0

**Security Features:**
- Built-in session management
- Secure cookie handling
- WSGI compliance
- Template auto-escaping

**Justification:** Industry-standard Python web framework with strong security track record

### 2. Flask-Login

**Version:** 0.6.3

**Security Features:**
- Session management
- User authentication
- Remember-me functionality
- Session protection modes

**Justification:** Provides secure user session management with protection against session hijacking

### 3. Flask-WTF

**Version:** 1.2.1

**Security Features:**
- CSRF protection
- Form validation
- File upload security
- Secure form rendering

**Justification:** Automatic CSRF protection on all forms, comprehensive validation framework

### 4. SQLAlchemy

**Version:** 3.1.1

**Security Features:**
- Parameterized queries
- SQL injection prevention
- Connection pooling
- Transaction management

**Justification:** ORM prevents SQL injection through automatic query parameterization

### 5. Werkzeug

**Version:** 3.0.1

**Security Features:**
- PBKDF2 password hashing
- Secure password verification
- Constant-time comparison
- 260,000 iterations

**Justification:** NIST-approved password hashing with configurable work factor

### 6. Cryptography

**Version:** 41.0.7

**Security Features:**
- Fernet encryption
- AES-128-CBC
- HMAC-SHA256
- Secure random generation

**Justification:** Industry-standard cryptography library, audited by security experts

### 7. Bcrypt

**Version:** 4.1.2

**Security Features:**
- Adaptive hashing
- Built-in salt
- Configurable work factor
- Resistant to rainbow tables

**Justification:** Alternative password hashing option, specifically designed for passwords

---

## Code Examples and Implementation

### Example 1: Secure User Registration

```python
@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration with secure password storage"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Check if user exists (prevent enumeration)
        existing_user = User.query.filter(
            (User.username == form.username.data) | 
            (User.email == form.email.data)
        ).first()
        
        if existing_user:
            # Generic error message
            flash('Registration failed. Please try again.', 'error')
            log_security_event('warning', f'Registration attempt: {form.username.data}')
            return redirect(url_for('register'))
        
        # Create new user with hashed password
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        log_security_event('info', f'New user registered: {user.username}')
        flash('Registration successful!', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)
```

**Security Features Demonstrated:**
- CSRF protection (automatic via form)
- Input validation (via RegistrationForm)
- Password hashing (via set_password)
- User enumeration prevention (generic error)
- Security logging
- SQL injection prevention (via ORM)

### Example 2: Secure Login with Brute Force Protection

```python
@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login with brute force protection"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        # Check if account is locked
        if user and user.is_account_locked():
            flash('Account locked. Try again later.', 'error')
            log_security_event('warning', f'Login on locked account: {form.username.data}')
            return redirect(url_for('login'))
        
        # Verify credentials (constant-time comparison)
        if user and user.check_password(form.password.data):
            user.reset_failed_login()
            
            # Regenerate session (prevent fixation)
            session.clear()
            login_user(user)
            session.permanent = True
            
            log_security_event('info', f'Successful login: {user.username}')
            flash('Login successful!', 'success')
            
            # Prevent open redirect
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('dashboard'))
        else:
            if user:
                user.increment_failed_login()
            
            # Generic error message
            flash('Invalid credentials.', 'error')
            log_security_event('warning', f'Failed login: {form.username.data}')
    
    return render_template('login.html', form=form)
```

**Security Features Demonstrated:**
- Account lockout mechanism
- Session regeneration
- Constant-time password comparison
- User enumeration prevention
- Open redirect prevention
- Security logging
- CSRF protection

### Example 3: Encrypted Data Storage

```python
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
        
        log_security_event('info', f'Data added: {form.data_type.data}', current_user.username)
        flash('Data stored securely!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_sensitive_data.html', form=form)
```

**Security Features Demonstrated:**
- Authentication required
- Data encryption at rest
- Input validation
- CSRF protection
- Security logging

---

## Testing and Verification

### 1. Security Testing Checklist

- [x] SQL Injection testing (parameterized queries)
- [x] XSS testing (auto-escaping verification)
- [x] CSRF testing (token validation)
- [x] Session security (cookie attributes)
- [x] Password hashing (PBKDF2-SHA256)
- [x] Account lockout (brute force protection)
- [x] Input validation (whitelist approach)
- [x] Encryption (Fernet implementation)
- [x] Security headers (all headers present)
- [x] Error handling (no information disclosure)

### 2. Manual Testing Procedures

**Test 1: SQL Injection Prevention**
```
Input: admin' OR '1'='1' --
Expected: Login fails, input treated as literal string
Result: ✓ PASS
```

**Test 2: XSS Prevention**
```
Input: <script>alert('XSS')</script>
Expected: Rendered as escaped HTML entities
Result: ✓ PASS
```

**Test 3: CSRF Protection**
```
Action: Submit form without CSRF token
Expected: 400 Bad Request error
Result: ✓ PASS
```

**Test 4: Account Lockout**
```
Action: 5 failed login attempts
Expected: Account locked for 5 minutes
Result: ✓ PASS
```

### 3. Security Header Verification

Use browser developer tools or curl to verify headers:

```bash
curl -I http://localhost:5000
```

Expected headers:
- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Content-Security-Policy: ...`
- `Strict-Transport-Security: ...` (HTTPS only)

---

## Conclusion

This application demonstrates comprehensive implementation of secure coding practices including:

1. **Secure Authentication:** PBKDF2-SHA256 password hashing with account lockout
2. **Vulnerability Protection:** SQL injection, XSS, CSRF, and clickjacking prevention
3. **Input Validation:** Server-side whitelist validation with strong password policy
4. **Data Encryption:** Fernet encryption for sensitive data at rest
5. **Security Monitoring:** Comprehensive logging of security events

All implementations follow OWASP guidelines and industry best practices. The application is ready for security assessment and demonstrates production-ready secure coding techniques.

---

**Document Version:** 1.0  
**Last Updated:** November 2025  
**Author:** [Your Name]  
**Module:** Secure Programming and Scripting - CA2
