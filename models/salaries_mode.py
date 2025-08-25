import sqlite3
from datetime import date

DB_NAME = "craving_crunch.db"

def get_connection():
    return sqlite3.connect(DB_NAME)


def init_salaries_table():
    """Optional: create salaries table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS salaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id INTEGER NOT NULL,
            base_salary REAL NOT NULL,
            bonus REAL DEFAULT 0,
            deductions REAL DEFAULT 0,
            net_salary REAL NOT NULL,
            pay_date TEXT NOT NULL,
            FOREIGN KEY (staff_id) REFERENCES staff(id)
        )
    """)
    conn.commit()
    conn.close()


def get_all_salaries(month=None, year=None):
    """Return all salaries, optionally filtered by month and year."""
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT id, staff_id, base_salary, bonus, deductions, net_salary, pay_date
        FROM salaries
    """
    params = ()

    if month and year:
        query += " WHERE strftime('%m', pay_date) = ? AND strftime('%Y', pay_date) = ?"
        params = (f"{month:02d}", str(year))

    query += " ORDER BY pay_date DESC"
    cursor.execute(query, params)
    items = cursor.fetchall()
    conn.close()
    return items


def add_salary(staff_id: int, base_salary: float, bonus: float = 0, deductions: float = 0, pay_date: str = None):
    """
    Always add a new salary record for a staff member.
    If pay_date is not provided, defaults to today's date.
    """
    if pay_date is None:
        pay_date = date.today().isoformat()

    net_salary = base_salary + bonus - deductions

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO salaries (staff_id, base_salary, bonus, deductions, net_salary, pay_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (staff_id, base_salary, bonus, deductions, net_salary, pay_date))

    conn.commit()
    conn.close()


def delete_salary(salary_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM salaries WHERE id = ?", (salary_id,))
    conn.commit()
    conn.close()
