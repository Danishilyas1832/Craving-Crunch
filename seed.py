import sqlite3

# Connect to database (make sure the path matches your DB file)
conn = sqlite3.connect("Craving_crunch.db")
cursor = conn.cursor()

# Clear existing data (optional, prevents duplicate entries if you run again)
cursor.execute("DELETE FROM users")

# Insert valid users
users = [
    ("admin", "admin123", "Admin"),
    ("manager1", "manager123", "Manager"),
    ("cashier1", "cashier123", "Cashier"),
]

cursor.executemany(
    "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
    users
)

# Save and close
conn.commit()
conn.close()

print("✅ Users seeded successfully!")
