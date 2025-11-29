"""
Flask extensions initialization.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def init_extensions(app):
    """
    Initialize Flask extensions.

    Parameters
    ----------
    app : Flask
        Flask application instance
    """
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "routes.login"
    login_manager.session_protection = "strong"
    csrf.init_app(app)
