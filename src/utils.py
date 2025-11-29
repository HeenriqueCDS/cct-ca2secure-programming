"""
Utility functions for the application.
"""

import logging
from flask import request

logging.basicConfig(
    filename="security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


def log_security_event(level, message, user="anonymous"):
    """
    Log security events with IP and user context.

    Parameters
    ----------
    level : str
        Logging level ('info', 'warning', 'error')
    message : str
        Event message to log
    user : str, optional
        Username (default 'anonymous')
    """
    ip = request.remote_addr if request else "N/A"
    full_message = f"{message} - IP: {ip} - User: {user}"

    if level == "info":
        logging.info(full_message)
    elif level == "warning":
        logging.warning(full_message)
    elif level == "error":
        logging.error(full_message)
