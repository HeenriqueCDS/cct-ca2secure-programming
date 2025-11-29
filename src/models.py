"""
Database models for the application.
"""

from datetime import datetime, timedelta

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from src.extensions import db
from src.config import Config
from src.utils import log_security_event


class User(UserMixin, db.Model):
    """
    User model with secure password hashing and account lockout.

    Attributes
    ----------
    username : str
        Unique username
    email : str
        User email address
    password_hash : str
        Hashed password using PBKDF2-SHA256
    failed_login_attempts : int
        Count of failed login attempts
    is_locked : bool
        Account lock status
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    failed_login_attempts = db.Column(db.Integer, default=0)
    is_locked = db.Column(db.Boolean, default=False)
    locked_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    sensitive_data = db.relationship(
        "SensitiveData", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        """
        Hash password using PBKDF2-SHA256.

        Parameters
        ----------
        password : str
            Plain text password
        """
        self.password_hash = generate_password_hash(
            password, method="pbkdf2:sha256", salt_length=16
        )

    def check_password(self, password):
        """
        Verify password using constant-time comparison.

        Parameters
        ----------
        password : str
            Plain text password to verify

        Returns
        -------
        bool
            True if password matches
        """
        return check_password_hash(self.password_hash, password)

    def is_account_locked(self):
        """
        Check if account is locked and handle expiration.

        Returns
        -------
        bool
            True if account is currently locked
        """
        if not self.is_locked:
            return False

        if self.locked_until and datetime.utcnow() > self.locked_until:
            self.is_locked = False
            self.failed_login_attempts = 0
            self.locked_until = None
            db.session.commit()
            return False

        return True

    def increment_failed_login(self):
        """
        Increment failed login attempts and lock if threshold exceeded.
        """
        self.failed_login_attempts += 1

        if self.failed_login_attempts >= Config.MAX_LOGIN_ATTEMPTS:
            self.is_locked = True
            self.locked_until = datetime.utcnow() + timedelta(
                seconds=Config.ACCOUNT_LOCKOUT_DURATION
            )
            log_security_event(
                "warning", f"Account locked: {self.username}", self.username
            )

        db.session.commit()

    def reset_failed_login(self):
        """
        Reset failed login attempts and update last login.
        """
        self.failed_login_attempts = 0
        self.is_locked = False
        self.locked_until = None
        self.last_login = datetime.utcnow()
        db.session.commit()


class SensitiveData(db.Model):
    """
    Model for storing encrypted sensitive data using Fernet.

    Attributes
    ----------
    user_id : int
        Foreign key to User
    data_type : str
        Type of sensitive data
    encrypted_data : bytes
        Encrypted data blob
    """

    __tablename__ = "sensitive_data"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    data_type = db.Column(db.String(50), nullable=False)
    encrypted_data = db.Column(db.LargeBinary, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_data(self, plaintext):
        """
        Encrypt data using Fernet before storage.

        Parameters
        ----------
        plaintext : str
            Data to encrypt
        """
        fernet = Config.get_fernet()
        self.encrypted_data = fernet.encrypt(plaintext.encode())

    def get_data(self):
        """
        Decrypt and return stored data.

        Returns
        -------
        str or None
            Decrypted data or None on error
        """
        try:
            fernet = Config.get_fernet()
            return fernet.decrypt(self.encrypted_data).decode()
        except Exception as e:
            log_security_event("error", f"Decryption failed: {str(e)}")
            return None
