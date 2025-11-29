"""
Middleware for security headers and request logging.
"""

from flask import request
from flask_login import current_user

from src.utils import log_security_event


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
