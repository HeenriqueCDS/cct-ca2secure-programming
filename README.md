# Globex Secure Web Application
## CCT College Dublin - Secure Programming CA2

A secure web application demonstrating industry-standard secure coding practices including authentication, encryption, and protection against common web vulnerabilities.

---

## 🔒 Security Features

### Authentication & Session Management
- ✅ PBKDF2-SHA256 password hashing (260,000 iterations)
- ✅ Secure session cookies (HttpOnly, Secure, SameSite)
- ✅ Account lockout after failed login attempts
- ✅ Session regeneration to prevent fixation attacks

### Vulnerability Protection
- ✅ **SQL Injection Prevention:** Parameterized queries via SQLAlchemy ORM
- ✅ **XSS Prevention:** Automatic output escaping via Jinja2
- ✅ **CSRF Protection:** Token-based protection on all forms
- ✅ **Clickjacking Prevention:** X-Frame-Options header

### Input Validation
- ✅ Server-side validation for all inputs
- ✅ Whitelist-based username validation
- ✅ Strong password requirements (12+ chars, mixed case, numbers, special chars)
- ✅ Email format validation

### Data Encryption
- ✅ Fernet encryption for sensitive data at rest
- ✅ AES-128-CBC with HMAC authentication
- ✅ Secure key management via environment variables

### Security Headers
- ✅ Content-Security-Policy
- ✅ Strict-Transport-Security (HSTS)
- ✅ X-Content-Type-Options
- ✅ X-Frame-Options
- ✅ X-XSS-Protection

### Monitoring & Logging
- ✅ Comprehensive security event logging
- ✅ Failed login attempt tracking
- ✅ Request logging with IP addresses

---

## 📋 Requirements

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

---

## 🚀 Installation & Setup

### Quick Start with Docker (Recommended)

The easiest way to run the application is using Docker:

```bash
# Make the script executable
chmod +x start-docker.sh

# Run the setup and start script
./start-docker.sh
```

The application will be available at: **http://localhost:5000**

For detailed Docker instructions, see **[DOCKER_GUIDE.md](DOCKER_GUIDE.md)**

### Manual Installation (Without Docker)

### 1. Clone or Download the Project

```bash
cd /home/henrique/www/CCT/SecurePrograming/CA2
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and set your configuration:

```env
# Generate a secure secret key
SECRET_KEY=your-secret-key-here

# Generate encryption key (run: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
ENCRYPTION_KEY=your-encryption-key-here

# Database (SQLite by default)
DATABASE_URL=sqlite:///secure_app.db

# Session lifetime in minutes
SESSION_LIFETIME_MINUTES=30

# Security settings
MAX_LOGIN_ATTEMPTS=5
ACCOUNT_LOCKOUT_DURATION=300
```

**Generate Secure Keys:**

```bash
# Generate SECRET_KEY
python3 -c "import secrets; print(secrets.token_hex(32))"

# Generate ENCRYPTION_KEY
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 5. Initialize Database

```bash
python3 app.py
```

The database will be created automatically on first run.

### 6. Run the Application

```bash
python3 app.py
```

The application will be available at: **http://localhost:5000**

---

## 📖 Usage

### Register a New Account

1. Navigate to http://localhost:5000
2. Click "Register"
3. Fill in the registration form:
   - **Username:** 3-20 characters, start with letter, alphanumeric + underscores
   - **Email:** Valid email format
   - **Password:** Minimum 12 characters with:
     - At least one uppercase letter
     - At least one lowercase letter
     - At least one digit
     - At least one special character

### Login

1. Click "Login"
2. Enter your credentials
3. After 5 failed attempts, account will be locked for 5 minutes

### Store Encrypted Data

1. After logging in, click "Add Data"
2. Enter data type (e.g., "Credit Card", "API Key")
3. Enter the sensitive data
4. Data is automatically encrypted before storage

### View Dashboard

- View account information
- See security status
- Access encrypted data (automatically decrypted for display)

---

## 🗂️ Project Structure

```
CA2/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore file
├── README.md                       # This file
├── SECURITY_DOCUMENTATION.md       # Comprehensive security documentation
├── templates/                      # HTML templates (Jinja2)
│   ├── base.html                   # Base template
│   ├── index.html                  # Home page
│   ├── register.html               # Registration form
│   ├── login.html                  # Login form
│   ├── dashboard.html              # User dashboard
│   ├── add_sensitive_data.html     # Add encrypted data
│   ├── 404.html                    # 404 error page
│   ├── 403.html                    # 403 error page
│   └── 500.html                    # 500 error page
├── static/                         # Static files
│   └── css/
│       └── style.css               # Application styles
└── secure_app.db                   # SQLite database (created on first run)
```

---

## 🧪 Testing

### Manual Security Testing

**Test SQL Injection Prevention:**
```
Username: admin' OR '1'='1' --
Password: anything
Expected: Login fails (input treated as literal string)
```

**Test XSS Prevention:**
```
Username: <script>alert('XSS')</script>
Expected: Rendered as escaped HTML entities
```

**Test CSRF Protection:**
```
Try submitting a form without CSRF token
Expected: 400 Bad Request error
```

**Test Account Lockout:**
```
Make 5 failed login attempts
Expected: Account locked for 5 minutes
```

### Verify Security Headers

```bash
curl -I http://localhost:5000
```

Expected headers:
- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Content-Security-Policy: ...`

---

## 🔐 Security Best Practices Implemented

### 1. Authentication
- Strong password hashing (PBKDF2-SHA256)
- Account lockout mechanism
- Session security with secure cookies
- Session regeneration on login

### 2. Input Validation
- Server-side validation (never trust client)
- Whitelist approach for usernames
- Strong password policy
- Email format validation

### 3. Output Encoding
- Automatic HTML escaping (Jinja2)
- Content Security Policy
- XSS prevention

### 4. Database Security
- Parameterized queries (SQLAlchemy ORM)
- No raw SQL queries
- SQL injection prevention

### 5. CSRF Protection
- Token-based protection (Flask-WTF)
- Automatic token validation
- SameSite cookie attribute

### 6. Encryption
- Fernet encryption for sensitive data
- AES-128-CBC with HMAC
- Secure key management

### 7. Security Headers
- Comprehensive HTTP security headers
- Clickjacking prevention
- MIME sniffing prevention
- XSS filter

### 8. Error Handling
- Generic error messages (prevent enumeration)
- Custom error pages
- Security event logging

---

## 📚 Technologies Used

| Technology | Version | Purpose |
|------------|---------|---------|
| **Flask** | 3.0.0 | Web framework |
| **Flask-Login** | 0.6.3 | User session management |
| **Flask-WTF** | 1.2.1 | Form handling & CSRF protection |
| **Flask-SQLAlchemy** | 3.1.1 | Database ORM |
| **Werkzeug** | 3.0.1 | Password hashing (PBKDF2) |
| **Cryptography** | 41.0.7 | Data encryption (Fernet) |
| **Bcrypt** | 4.1.2 | Alternative password hashing |
| **python-dotenv** | 1.0.0 | Environment variable management |
| **email-validator** | 2.1.0 | Email validation |
| **WTForms** | 3.1.1 | Form validation |

---

## 📝 Documentation

For comprehensive security documentation, see:
- **[SECURITY_DOCUMENTATION.md](SECURITY_DOCUMENTATION.md)** - Detailed security implementation guide

---

## 🚨 Production Deployment Considerations

### ⚠️ Important: This is a demonstration application

Before deploying to production:

1. **Use HTTPS Only**
   - Obtain SSL/TLS certificate
   - Enable `SESSION_COOKIE_SECURE`
   - Force HTTPS redirects

2. **Use Production WSGI Server**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

3. **Use Production Database**
   - PostgreSQL or MySQL instead of SQLite
   - Enable connection pooling
   - Regular backups

4. **Secure Key Management**
   - Use AWS Secrets Manager, Azure Key Vault, or HashiCorp Vault
   - Never commit keys to version control
   - Implement key rotation

5. **Enable Security Monitoring**
   - Set up log aggregation (ELK stack, Splunk)
   - Configure alerts for security events
   - Regular security audits

6. **Additional Security Measures**
   - Rate limiting (Flask-Limiter)
   - Web Application Firewall (WAF)
   - DDoS protection
   - Regular security updates

7. **Disable Debug Mode**
   ```python
   app.run(debug=False)  # NEVER use debug=True in production
   ```

---

## 🐛 Troubleshooting

### Issue: "No module named 'flask'"
**Solution:** Activate virtual environment and install dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: "Database locked" error
**Solution:** SQLite doesn't handle concurrent writes well. Use PostgreSQL for production.

### Issue: CSRF token missing
**Solution:** Ensure `{{ form.hidden_tag() }}` is in all forms

### Issue: Encryption key error
**Solution:** Generate and set ENCRYPTION_KEY in .env file

---

## 📄 License

This project is created for educational purposes as part of CCT College Dublin coursework.

---

## 👨‍💻 Author

**Student:** [Your Name]  
**Module:** Secure Programming and Scripting  
**Institution:** CCT College Dublin  
**Date:** November 2025

---

## 🙏 Acknowledgments

- CCT College Dublin for the course material
- OWASP for security guidelines
- Flask and Python communities for excellent documentation

---

## 📞 Support

For questions or issues:
1. Review the [SECURITY_DOCUMENTATION.md](SECURITY_DOCUMENTATION.md)
2. Check the troubleshooting section above
3. Contact your course instructor

---

**⚠️ Security Notice:** This application demonstrates secure coding practices for educational purposes. Always conduct thorough security testing before deploying any application to production.
