"""
User authentication service - signup, login, password hashing.
"""
from werkzeug.security import generate_password_hash, check_password_hash
from models.database import get_db_connection


def create_user(username, email, password):
    """
    Register a new user.
    Returns (success, message).
    """
    password_hash = generate_password_hash(password)

    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        conn.commit()
        return True, "Account created successfully!"
    except Exception as e:
        if "UNIQUE" in str(e):
            return False, "Username or email already exists."
        return False, "Could not create account. Try again."
    finally:
        conn.close()


def verify_user(username, password):
    """
    Check login credentials.
    Returns user dict if valid, else None.
    """
    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()

    if user and check_password_hash(user["password_hash"], password):
        return dict(user)
    return None


def get_user_by_id(user_id):
    """Fetch user by id."""
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(user) if user else None
