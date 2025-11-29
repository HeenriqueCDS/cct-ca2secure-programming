"""
Application configuration module.
"""

import os
import secrets
from datetime import timedelta

from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()


class Config:
    """
    Application configuration class.

    Attributes
    ----------
    SECRET_KEY : str
        Flask secret key for session management
    SQLALCHEMY_DATABASE_URI : str
        Database connection URI
    SESSION_COOKIE_SECURE : bool
        Enable secure cookie flag
    """

    SECRET_KEY = os.environ.get("SECRET_KEY", secrets.token_hex(32))
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///secure_app.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(
        minutes=int(os.environ.get("SESSION_LIFETIME_MINUTES", 30))
    )

    MAX_LOGIN_ATTEMPTS = int(os.environ.get("MAX_LOGIN_ATTEMPTS", 5))
    ACCOUNT_LOCKOUT_DURATION = int(os.environ.get("ACCOUNT_LOCKOUT_DURATION", 300))

    ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY")
    if not ENCRYPTION_KEY:
        ENCRYPTION_KEY = Fernet.generate_key()
        print(f"Generated encryption key: {ENCRYPTION_KEY.decode()}")
        print("Add this to your .env file as ENCRYPTION_KEY")

    @staticmethod
    def get_fernet():
        """
        Get Fernet encryption instance.

        Returns
        -------
        Fernet
            Fernet encryption instance
        """
        key = Config.ENCRYPTION_KEY
        if isinstance(key, str):
            key = key.encode()
        return Fernet(key)
