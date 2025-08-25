# File: models/inventory_model.py
from database.db import get_connection

def get_all_items():
    """
    Returns a list of tuples: (item_name, price, stock_qty)
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name, price, stock_qty FROM menu_items")
    items = cursor.fetchall()
    conn.close()
    return items

def add_menu_item(name, price, stock_qty):
    """
    Adds or updates an item in the menu_items table.
    If item already exists, update price & stock instead of inserting duplicate.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Check if item already exists
    cursor.execute("SELECT id, stock_qty FROM menu_items WHERE name = ?", (name,))
    row = cursor.fetchone()

    if row:  # item exists → update stock and price
        item_id, existing_stock = row
        new_stock = existing_stock + stock_qty  # increase stock
        cursor.execute(
            "UPDATE menu_items SET price = ?, stock_qty = ? WHERE id = ?",
            (price, new_stock, item_id)
        )
    else:  # item does not exist → insert new
        cursor.execute(
            "INSERT INTO menu_items (name, price, stock_qty) VALUES (?, ?, ?)",
            (name, price, stock_qty)
        )
    conn.commit()
    conn.close()

def update_stock(name, new_stock):
    """Update stock quantity for a given item"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE menu_items SET stock_qty = ? WHERE name = ?", (new_stock, name))
    conn.commit()
    conn.close()

def delete_item(name: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM menu_items WHERE name = ?", (name,))
    conn.commit()
    conn.close()