"""
WTForms form definitions with validation.
"""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Regexp, ValidationError


class RegistrationForm(FlaskForm):
    """
    Registration form with validation and CSRF protection.

    Attributes
    ----------
    username : StringField
        Username field with validation
    email : EmailField
        Email field with validation
    password : PasswordField
        Password field with strength requirements
    """

    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Username is required"),
            Length(min=3, max=20, message="Username must be 3-20 characters"),
            Regexp(
                r"^[a-zA-Z][a-zA-Z0-9_]*$",
                message="Username must start with a letter and contain only letters, numbers, and underscores",
            ),
        ],
    )

    email = EmailField(
        "Email",
        validators=[
            DataRequired(message="Email is required"),
            Email(message="Invalid email format"),
            Length(max=254, message="Email too long"),
        ],
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required"),
            Length(min=12, max=128, message="Password must be 12-128 characters"),
        ],
    )

    def validate_password(self, field):
        """
        Validate password strength requirements.

        Parameters
        ----------
        field : PasswordField
            Password field to validate

        Raises
        ------
        ValidationError
            If password doesn't meet requirements
        """
        password = field.data

        if not any(c.isupper() for c in password):
            raise ValidationError("Password must contain at least one uppercase letter")

        if not any(c.islower() for c in password):
            raise ValidationError("Password must contain at least one lowercase letter")

        if not any(c.isdigit() for c in password):
            raise ValidationError("Password must contain at least one digit")

        if not any(c in '!@#$%^&*(),.?":{}|<>' for c in password):
            raise ValidationError(
                "Password must contain at least one special character"
            )


class LoginForm(FlaskForm):
    """
    Login form with CSRF protection.

    Attributes
    ----------
    username : StringField
        Username field
    password : PasswordField
        Password field
    """

    username = StringField(
        "Username", validators=[DataRequired(message="Username is required")]
    )
    password = PasswordField(
        "Password", validators=[DataRequired(message="Password is required")]
    )


class SensitiveDataForm(FlaskForm):
    """
    Form for submitting sensitive data.

    Attributes
    ----------
    data_type : StringField
        Type of sensitive data
    data_value : TextAreaField
        Sensitive data value
    """

    data_type = StringField("Data Type", validators=[DataRequired(), Length(max=50)])
    data_value = TextAreaField(
        "Data Value", validators=[DataRequired(), Length(max=1000)]
    )
