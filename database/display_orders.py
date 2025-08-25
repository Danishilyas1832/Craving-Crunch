from database.db import get_connection
from collections import defaultdict

def display_orders():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT o.id, o.username, o.order_type, o.total_amount, o.order_time,
               od.item_name, od.quantity, od.price
        FROM orders o
        JOIN order_details od ON o.id = od.order_id
        ORDER BY o.id
    """)

    rows = cursor.fetchall()
    conn.close()

    # Group items by order_id
    orders = defaultdict(list)
    for order_id, username, order_type, total, order_time, item_name, qty, price in rows:
        orders[order_id].append({
            "username": username,
            "order_type": order_type,
            "total": total,
            "order_time": order_time,
            "item_name": item_name,
            "qty": qty,
            "price": price
        })

    # Print orders nicely
    for order_id, items in orders.items():
        print(f"\nOrder ID: {order_id}")
        print(f"Username: {items[0]['username']}")
        print(f"Order Type: {items[0]['order_type']}")
        print(f"Order Time: {items[0]['order_time']}")
        print("Items:")
        for item in items:
            print(f"  - {item['item_name']} x{item['qty']} = {item['price']}")
        print(f"Total Amount: {items[0]['total']}")
        print("-" * 40)

# Call the function
display_orders()
