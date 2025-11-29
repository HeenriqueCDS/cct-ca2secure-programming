"""
Error handlers for the application.
"""

from flask import render_template

from src.utils import log_security_event


def register_error_handlers(app):
    """
    Register error handlers with the Flask app.

    Parameters
    ----------
    app : Flask
        Flask application instance
    """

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
