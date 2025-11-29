# Project Structure

This Flask application follows best practices with a modular architecture separating concerns into different modules.

## Directory Structure

```
CA2/
├── app/
│   └── app.py              # Application entry point
├── src/
│   ├── __init__.py         # Package initialization
│   ├── app_factory.py      # Application factory pattern
│   ├── config.py           # Configuration management
│   ├── extensions.py       # Flask extensions initialization
│   ├── models.py           # Database models
│   ├── forms.py            # WTForms definitions
│   ├── routes.py           # Application routes (Blueprint)
│   ├── middleware.py       # Security middleware
│   ├── error_handlers.py   # Error handling
│   └── utils.py            # Utility functions
├── templates/              # Jinja2 templates
├── static/                 # Static assets (CSS, JS, images)
├── venv/                   # Virtual environment
└── requirements.txt        # Python dependencies
```

## Module Breakdown

### `app/app.py` - Entry Point
- Main application entry point
- Initializes the Flask app using the factory pattern
- Creates database tables
- Starts the development server

### `src/config.py` - Configuration
- Application configuration class
- Environment variable management
- Security settings (session, cookies, encryption)
- Database configuration

### `src/extensions.py` - Extensions
- Flask extension instances (SQLAlchemy, LoginManager, CSRF)
- Extension initialization function

### `src/models.py` - Database Models
- **User**: User authentication with password hashing and account lockout
- **SensitiveData**: Encrypted data storage using Fernet

### `src/forms.py` - Forms
- **RegistrationForm**: User registration with validation
- **LoginForm**: User login
- **SensitiveDataForm**: Sensitive data submission

### `src/routes.py` - Routes (Blueprint)
- All application routes organized in a Blueprint
- Authentication routes (login, register, logout)
- Dashboard and data management routes

### `src/middleware.py` - Middleware
- Security headers injection
- Request logging for security monitoring

### `src/error_handlers.py` - Error Handlers
- Custom error pages (404, 500, 403)
- Error logging

### `src/utils.py` - Utilities
- Security event logging
- Helper functions

### `src/app_factory.py` - Application Factory
- Creates and configures Flask application
- Registers blueprints, middleware, and error handlers
- Follows the application factory pattern for testability

## Running the Application

### Development Mode

```bash
# Activate virtual environment
source venv/bin/activate

# Run the application
python app/app.py
```

The application will be available at: `http://localhost:5001`

### Production Mode

For production, use a WSGI server like Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5001 "app.app:app"
```

## Benefits of This Structure

1. **Separation of Concerns**: Each module has a single responsibility
2. **Testability**: Application factory pattern makes testing easier
3. **Scalability**: Easy to add new features without cluttering
4. **Maintainability**: Clear organization makes code easier to understand
5. **Reusability**: Modules can be imported and reused
6. **Best Practices**: Follows Flask and Python best practices

## Security Features

- CSRF protection on all forms
- Password hashing with PBKDF2-SHA256
- Account lockout after failed login attempts
- Session security (secure cookies, HTTPOnly, SameSite)
- Security headers (CSP, X-Frame-Options, etc.)
- Encrypted sensitive data storage
- Security event logging
- Input validation and sanitization
