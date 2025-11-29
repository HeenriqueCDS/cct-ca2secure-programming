"""
Application routes and view functions.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user

from src.extensions import db
from src.models import User, SensitiveData
from src.forms import RegistrationForm, LoginForm, SensitiveDataForm
from src.utils import log_security_event

bp = Blueprint("routes", __name__)


@bp.route("/")
def index():
    """
    Render home page.

    Returns
    -------
    str
        Rendered HTML template
    """
    return render_template("index.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    """
    Handle user registration with validation and password hashing.

    Returns
    -------
    str or Response
        Rendered template or redirect
    """
    if current_user.is_authenticated:
        return redirect(url_for("routes.dashboard"))

    form = RegistrationForm()

    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.email.data)
        ).first()

        if existing_user:
            flash(
                "Registration failed. Please check your information and try again.",
                "error",
            )
            log_security_event(
                "warning",
                f"Registration attempt with existing credentials: {form.username.data}",
            )
            return redirect(url_for("routes.register"))

        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        log_security_event(
            "info", f"New user registered: {user.username}", user.username
        )
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("routes.login"))

    return render_template("register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    """
    Handle user login with brute force protection.

    Returns
    -------
    str or Response
        Rendered template or redirect
    """
    if current_user.is_authenticated:
        return redirect(url_for("routes.dashboard"))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user and user.is_account_locked():
            flash(
                "Account is locked due to too many failed login attempts. Please try again later.",
                "error",
            )
            log_security_event(
                "warning", f"Login attempt on locked account: {form.username.data}"
            )
            return redirect(url_for("routes.login"))

        if user and user.check_password(form.password.data):
            user.reset_failed_login()
            session.clear()
            login_user(user)
            session.permanent = True

            log_security_event(
                "info", f"Successful login: {user.username}", user.username
            )
            flash("Login successful!", "success")

            next_page = request.args.get("next")
            if next_page and next_page.startswith("/"):
                return redirect(next_page)
            return redirect(url_for("routes.dashboard"))
        else:
            if user:
                user.increment_failed_login()

            flash("Invalid credentials. Please try again.", "error")
            log_security_event(
                "warning", f"Failed login attempt for: {form.username.data}"
            )

    return render_template("login.html", form=form)


@bp.route("/dashboard")
@login_required
def dashboard():
    """
    Render user dashboard with decrypted sensitive data.

    Returns
    -------
    str
        Rendered dashboard template
    """
    user_data = SensitiveData.query.filter_by(user_id=current_user.id).all()

    decrypted_data = []
    for item in user_data:
        decrypted_value = item.get_data()
        if decrypted_value:
            decrypted_data.append(
                {
                    "id": item.id,
                    "type": item.data_type,
                    "value": decrypted_value,
                    "created": item.created_at,
                }
            )

    return render_template(
        "dashboard.html", user=current_user, sensitive_data=decrypted_data
    )


@bp.route("/add-sensitive-data", methods=["GET", "POST"])
@login_required
def add_sensitive_data():
    """
    Handle adding encrypted sensitive data.

    Returns
    -------
    str or Response
        Rendered template or redirect
    """
    form = SensitiveDataForm()

    if form.validate_on_submit():
        sensitive = SensitiveData(
            user_id=current_user.id, data_type=form.data_type.data
        )
        sensitive.set_data(form.data_value.data)

        db.session.add(sensitive)
        db.session.commit()

        log_security_event(
            "info",
            f"Sensitive data added: {form.data_type.data}",
            current_user.username,
        )
        flash("Sensitive data stored securely!", "success")
        return redirect(url_for("routes.dashboard"))

    return render_template("add_sensitive_data.html", form=form)


@bp.route("/logout")
@login_required
def logout():
    """
    Handle user logout with session cleanup.

    Returns
    -------
    Response
        Redirect to index
    """
    log_security_event(
        "info", f"User logged out: {current_user.username}", current_user.username
    )
    logout_user()
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("routes.index"))
