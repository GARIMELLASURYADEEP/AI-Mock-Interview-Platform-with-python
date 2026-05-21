"""
Route decorators for authentication checks.
"""
from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(f):
    """Redirect to login if user is not logged in."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated_function
