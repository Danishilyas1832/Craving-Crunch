import sqlite3

conn = sqlite3.connect("craving_crunch.db")
cursor = conn.cursor()

# Create staff table if it doesn't exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS staff (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    staff_name TEXT NOT NULL,
    role TEXT NOT NULL
)
""")
print("✅ 'staff' table ensured.")

conn.commit()
conn.close()
