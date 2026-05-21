"""
AI-Powered Mock Interview & Skill Evaluation Platform
Main Flask application entry point.

Run: python app.py
Then open: http://127.0.0.1:5000
"""
from flask import Flask, redirect, url_for, session
from config import Config
from models.database import init_database

from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.interview_routes import interview_bp


def create_app():
    """Create and configure Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)

    init_database()

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(interview_bp)

    @app.route("/")
    def index():
        if "user_id" in session:
            return redirect(url_for("dashboard.home"))
        return redirect(url_for("auth.login"))

    @app.errorhandler(404)
    def not_found(e):
        return "<h1>404 - Page Not Found</h1><a href='/'>Go Home</a>", 404

    @app.errorhandler(500)
    def server_error(e):
        return "<h1>500 - Server Error</h1><p>Check terminal for details.</p>", 500

    return app


app = create_app()


def print_startup_info():
    """Print config status in terminal when server starts."""
    print("=" * 55)
    print("  InterviewAI - Mock Interview Platform")
    print("=" * 55)
    print(f"  URL:      http://127.0.0.1:5000")
    print(f"  Model:    {Config.AI_MODEL}")
    print(f"  API URL:  {Config.OPENROUTER_BASE_URL}")

    if Config.OPENROUTER_API_KEY:
        print(f"  API Key:  Loaded ({len(Config.OPENROUTER_API_KEY)} chars)")
        print("  AI Debug: http://127.0.0.1:5000/api/ai/status")
    else:
        print("  API Key:  MISSING - add OPENROUTER_API_KEY to .env")

    print("=" * 55)
    print("  Watch this terminal for [InterviewAI] logs during interviews")
    print("=" * 55)


if __name__ == "__main__":
    print_startup_info()
    app.run(debug=Config.DEBUG, host="127.0.0.1", port=5000, use_reloader=False)
