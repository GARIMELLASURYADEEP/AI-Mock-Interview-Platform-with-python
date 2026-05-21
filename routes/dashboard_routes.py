"""
Dashboard routes - home, stats, interview history.
"""
from flask import Blueprint, render_template, session
from utils.decorators import login_required
from services.interview_service import get_dashboard_stats, get_user_interview_history, CATEGORIES, DIFFICULTIES

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def home():
    """Main dashboard with stats and recent interviews."""
    user_id = session["user_id"]
    stats = get_dashboard_stats(user_id)
    history = get_user_interview_history(user_id, limit=8)

    return render_template(
        "dashboard.html",
        stats=stats,
        history=history,
        categories=CATEGORIES,
        difficulties=DIFFICULTIES,
        username=session.get("username"),
    )
