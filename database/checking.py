import sqlite3

conn = sqlite3.connect("craving_crunch.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(orders)")
columns = cursor.fetchall()
for col in columns:
    print(col)

conn.close()
