"""
SQLite database connection and helper functions.
Uses basic SQL queries suitable for beginners.
"""
import sqlite3
import os
from config import Config


def get_db_connection():
    """Open a connection to SQLite database."""
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn


def init_database():
    """Create database tables from schema.sql if they don't exist."""
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)

    schema_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "database", "schema.sql"
    )

    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn = get_db_connection()
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()
