# Quick Start Guide

## Application Structure Overview

The application has been refactored into a professional, modular structure:

```
├── app/app.py          ← Entry point (run this)
├── src/                ← All application logic
│   ├── config.py       ← Configuration
│   ├── models.py       ← Database models
│   ├── routes.py       ← URL routes
│   ├── forms.py        ← Form validation
│   └── ...             ← Other modules
├── templates/          ← HTML templates
└── static/             ← CSS, JS, images
```

## Running the Application

### 1. Activate Virtual Environment
```bash
source venv/bin/activate
```

### 2. Run the Application
```bash
python app/app.py
```

### 3. Access the Application
Open your browser and navigate to:
```
http://localhost:5001
```

## What Changed?

### Old Structure (Monolithic)
- Everything in one `app.py` file (697 lines)
- Hard to maintain and test
- Difficult to navigate

### New Structure (Modular)
- Separated into logical modules in `src/` directory
- Clean entry point in `app/app.py` (25 lines)
- Easy to maintain, test, and extend
- Follows Flask best practices

## Module Responsibilities

| Module | What It Does |
|--------|--------------|
| `app/app.py` | Application entry point |
| `src/config.py` | Configuration and settings |
| `src/models.py` | User and SensitiveData models |
| `src/routes.py` | All URL routes and views |
| `src/forms.py` | Form definitions and validation |
| `src/middleware.py` | Security headers and logging |
| `src/extensions.py` | Flask extensions (DB, Auth, CSRF) |
| `src/utils.py` | Helper functions |
| `src/error_handlers.py` | Error pages (404, 500, 403) |
| `src/app_factory.py` | Creates Flask app instance |

## Key Features Preserved

✅ User registration and authentication
✅ Password hashing (PBKDF2-SHA256)
✅ Account lockout after failed logins
✅ Encrypted sensitive data storage
✅ CSRF protection
✅ Security headers
✅ Security event logging
✅ Session management

## Development Commands

### Format Code with Black
```bash
python -m black src/ app/
```

### Check Running Processes
```bash
ps aux | grep "python app/app.py"
```

### Stop the Application
```bash
pkill -f "python app/app.py"
```

### View Security Logs
```bash
tail -f security.log
```

## Production Deployment

For production, use Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5001 "app.app:app"
```

## Troubleshooting

### Port Already in Use
If port 5001 is in use, change it in `app/app.py`:
```python
app.run(debug=True, host="0.0.0.0", port=5002)  # Change port
```

### Import Errors
Make sure you're in the project root directory:
```bash
cd /home/henrique/www/CCT/SecurePrograming/CA2
```

### Database Issues
Delete the database and restart:
```bash
rm secure_app.db
python app/app.py
```

## Documentation

- `PROJECT_STRUCTURE.md` - Detailed structure explanation
- `REFACTORING_SUMMARY.md` - What changed and why
- `README.md` - Original project documentation

## Need Help?

Check the docstrings in each module - they're comprehensive and follow numpy style!
