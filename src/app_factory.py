"""
Application factory for creating Flask app instances.
"""

from flask import Flask

from src.config import Config
from src.extensions import db, login_manager, init_extensions
from src.models import User
from src.routes import bp as routes_bp
from src.middleware import add_security_headers, log_request
from src.error_handlers import register_error_handlers


def create_app(config_class=Config):
    """
    Create and configure Flask application.

    Parameters
    ----------
    config_class : class, optional
        Configuration class to use

    Returns
    -------
    Flask
        Configured Flask application instance
    """
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(config_class)

    init_extensions(app)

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

    app.register_blueprint(routes_bp)

    app.after_request(add_security_headers)
    app.before_request(log_request)

    register_error_handlers(app)

    return app
