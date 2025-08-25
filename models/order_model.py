# File: models/orders_model.py
from database.db import get_connection
from datetime import datetime

def save_order(order_items, total_amount, username, order_type="Dine-in"):
    """
    order_items: list of tuples (item_name, quantity, price)
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Create orders table if not exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            order_type TEXT,
            total_amount REAL,
            order_time TEXT
        )
    """)

    # Create order_details table if not exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            item_name TEXT,
            quantity INTEGER,
            price REAL,
            FOREIGN KEY(order_id) REFERENCES orders(id)
        )
    """)

    # Insert order
    # Insert order
    order_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO orders (username, order_type, total_amount, order_time, date)
        VALUES (?, ?, ?, ?, ?)
    """, (username, order_type, total_amount, order_time, order_time))  # using same timestamp for date

    order_id = cursor.lastrowid

    # Insert order details
    for item_name, qty, price in order_items:
        cursor.execute("INSERT INTO order_details (order_id, item_name, quantity, price) VALUES (?, ?, ?, ?)",
                       (order_id, item_name, qty, price))

    conn.commit()
    conn.close()
