# models/staff_model.py
import sqlite3

DB_NAME = "craving_crunch.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_staff_table():
    """Create staff table if it doesn't exist"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            role TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def get_all_staff():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, role FROM staff")
    staff_list = cursor.fetchall()
    conn.close()
    return staff_list

def add_or_update_staff(name, role, staff_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    if staff_id:  # update by ID
        cursor.execute("UPDATE staff SET name = ?, role = ? WHERE id = ?", (name, role, staff_id))
    else:  # add new or update by name
        cursor.execute("SELECT id FROM staff WHERE name = ?", (name,))
        existing = cursor.fetchone()
        if existing:
            cursor.execute("UPDATE staff SET role = ? WHERE id = ?", (role, existing[0]))
        else:
            cursor.execute("INSERT INTO staff (name, role) VALUES (?, ?)", (name, role))
    conn.commit()
    conn.close()


def delete_staff(staff_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM staff WHERE id = ?", (staff_id,))
    conn.commit()
    conn.close()
