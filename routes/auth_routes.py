"""
Authentication routes - signup, login, logout.
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from services.auth_service import create_user, verify_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    """Register new user."""
    if "user_id" in session:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.", "danger")
        elif password != confirm:
            flash("Passwords do not match.", "danger")
        elif len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
        else:
            success, message = create_user(username, email, password)
            if success:
                flash(message, "success")
                return redirect(url_for("auth.login"))
            flash(message, "danger")

    return render_template("signup.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """User login with Flask session."""
    if "user_id" in session:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = verify_user(username, password)
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("dashboard.home"))
        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    """Clear session and logout."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
