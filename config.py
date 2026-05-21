"""
Application configuration.
Reads settings from environment variables (.env file).
"""
import os
from dotenv import load_dotenv

# Always load .env from project folder (works even if cwd differs)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Central config used by Flask app."""

    # Flask secret key for session cookies
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

    # SQLite database file path
    DATABASE_PATH = os.path.join(BASE_DIR, "database", "interview.db")

    # OpenRouter API settings (DeepSeek V4 Flash - free)
    # Set in .env file: OPENROUTER_API_KEY=your_key
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
    AI_MODEL = "deepseek/deepseek-v4-flash:free"

    # How many questions per interview session
    QUESTIONS_PER_INTERVIEW = 5

    # Debug mode for local development
    DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"
