from database.db import get_connection

def get_daily_sales_report():
    """
    Returns a list of tuples: (date, number_of_orders, total_sales)
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DATE(order_time) as order_date, COUNT(*) as num_orders, SUM(total_amount) as total_sales
        FROM orders
        GROUP BY DATE(order_time)
        ORDER BY DATE(order_time) DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data

def get_item_sales_report():
    """
    Returns a list of tuples: (item_name, total_quantity_sold, total_revenue)
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT item_name, SUM(quantity) as total_qty, SUM(price) as total_revenue
        FROM order_details
        GROUP BY item_name
        ORDER BY SUM(quantity) DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data

def get_user_sales_report():
    """
    Returns a list of tuples: (username, number_of_orders, total_sales)
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT username, COUNT(*) as num_orders, SUM(total_amount) as total_sales
        FROM orders
        GROUP BY username
        ORDER BY total_sales DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data
