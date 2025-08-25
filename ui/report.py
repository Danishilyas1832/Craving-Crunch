from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QSizePolicy, QHBoxLayout, QDateEdit
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QDate
from database.db import get_connection


class ReportsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Orders History Report")
        self.setGeometry(400, 200, 1100, 650)

        # --- Main Layout ---
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # --- Title ---
        title = QLabel("Orders History Report")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(title)

        # --- Filter Layout ---
        filter_layout = QHBoxLayout()

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setFont(QFont("Arial", 12))
        filter_layout.addWidget(QLabel("Select Date:"))
        filter_layout.addWidget(self.date_edit)

        # Refresh button
        self.btn_refresh = QPushButton("Refresh Orders")
        self.btn_refresh.setFont(QFont("Arial", 12))
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 16px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
        """)
        self.btn_refresh.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn_refresh.clicked.connect(self.load_orders)

        filter_layout.addWidget(self.btn_refresh)
        self.layout.addLayout(filter_layout)

        # --- Total Sales Label ---
        self.total_sales_label = QLabel("Total Sales: 0")
        self.total_sales_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.total_sales_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.total_sales_label)

        # --- Orders Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Order ID", "Username", "Order Type", "Order Time",
            "Item Name", "Quantity", "Price", "Status"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.layout.addWidget(self.table)

        # --- Load Initial Orders ---
        self.load_orders()

    def load_orders(self):
        conn = get_connection()
        cursor = conn.cursor()

        # Selected date
        selected_date = self.date_edit.date().toString("yyyy-MM-dd")

        # --- Get total sales for the date ---
        cursor.execute("""
            SELECT SUM(total_amount) 
            FROM orders
            WHERE DATE(order_time) = ?
        """, (selected_date,))
        total_sales = cursor.fetchone()[0] or 0
        self.total_sales_label.setText(f"Total Sales: {total_sales}")

        # --- Get orders for the date ---
        query = """
            SELECT 
                o.id AS order_id,
                o.username,
                o.order_type,
                o.order_time,
                od.item_name,
                od.quantity,
                od.price,
                od.status
            FROM orders o
            JOIN order_details od ON o.id = od.order_id
            WHERE DATE(o.order_time) = ?
            ORDER BY o.order_time DESC
        """
        cursor.execute(query, (selected_date,))
        rows = cursor.fetchall()
        conn.close()

        # Fill table
        self.table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))
