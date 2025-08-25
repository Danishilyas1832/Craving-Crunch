# File: models/users_model.py
import sqlite3
from database.db import get_connection


def check_user_credentials(username, password):
    """
    Returns (True, role) if credentials are correct, else (False, None)
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()

    conn.close()

    if user:
        # user[3] is role assuming table columns: id, username, password, role
        return True, user[3]
    else:
        return False, None
