from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QSizePolicy
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db import get_connection

class OrdersHistoryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Orders History")
        self.setGeometry(400, 150, 950, 500)
        self.setup_ui()
        self.load_orders()

    def setup_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # --- Title ---
        title = QLabel("Orders History")
        title.setFont(QFont("Arial", 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(title)

        # --- Orders Table ---
        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(8)
        self.orders_table.setHorizontalHeaderLabels([
            "Order ID", "Username", "Order Type","Item Name", "Quantity", "Total", "Order Time", "Status"
        ])
        self.orders_table.horizontalHeader().setStretchLastSection(True)
        self.orders_table.setStyleSheet("""
            QTableWidget {
                background-color: #f9f9f9;
                border: 1px solid #ccc;
            }
            QTableWidget::item:selected {
                background-color: #4CAF50;
                color: white;
            }
        """)
        self.layout.addWidget(self.orders_table)

        # --- Refresh Button ---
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
        self.btn_refresh.clicked.connect(self.reload_window)
        self.layout.addWidget(self.btn_refresh, alignment=Qt.AlignCenter)

        self.setLayout(self.layout)
        self.setStyleSheet("background-color: #ffffff;")

    from PyQt5.QtWidgets import QPushButton

    def load_orders(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
                   SELECT 
                       o.id AS order_id,
                       o.username,
                       o.order_type,
                       od.item_name,
                       od.quantity,
                       od.price,
                       o.order_time,
                       od.status
                   FROM orders o
                   JOIN order_details od ON o.id = od.order_id
                   ORDER BY o.id DESC
               """)

        orders = cursor.fetchall()
        conn.close()

        self.orders_table.setRowCount(len(orders))

        for row_idx, order in enumerate(orders):
            for col_idx, val in enumerate(order):
                if col_idx == 7:  # Status column
                    if val and val.lower() == "pending":
                        # Show Serve button
                        btn = QPushButton("Pending")
                        btn.setStyleSheet("""
                                   QPushButton {
                                       background-color: #ff9800;
                                       color: white;
                                       border-radius: 5px;
                                       padding: 3px 8px;
                                   }
                                   QPushButton:hover {
                                       background-color: #e68900;
                                   }
                               """)
                        btn.clicked.connect(lambda _, oid=order[0], row=row_idx: self.mark_as_served(oid, row))
                        self.orders_table.setCellWidget(row_idx, col_idx, btn)
                    else:
                        # Already served
                        item = QTableWidgetItem("Served")
                        item.setForeground(Qt.darkGreen)
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)  # 🔒 read-only
                        self.orders_table.setItem(row_idx, col_idx, item)
                else:
                    item = QTableWidgetItem(str(val) if val is not None else "")
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)  # 🔒 read-only
                    self.orders_table.setItem(row_idx, col_idx, item)

    def mark_as_served(self, order_id, row):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE order_details SET status = 'served' WHERE order_id = ?", (order_id,))
        conn.commit()
        conn.close()

        # Update UI
        item = QTableWidgetItem("Served")
        item.setForeground(Qt.darkGreen)
        self.orders_table.setItem(row, 7, item)

    def show_order_details(self):
        selected_row = self.orders_table.currentRow()
        if selected_row < 0:
            return

        order_id = int(self.orders_table.item(selected_row, 0).text())
        status = self.orders_table.item(selected_row, 6).text()

        # Fetch order items
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT item_name, quantity, price FROM order_details WHERE order_id = ?", (order_id,))
        items = cursor.fetchall()
        conn.close()

        # --- Details Window ---
        details_window = QWidget()
        details_window.setWindowTitle(f"Order {order_id} Details")
        details_window.setGeometry(500, 200, 500, 350)
        details_layout = QVBoxLayout()
        details_layout.setContentsMargins(15, 15, 15, 15)
        details_layout.setSpacing(10)

        # Title
        title = QLabel(f"Order {order_id} Details - Status: {status}")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        details_layout.addWidget(title)

        # Table
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Item Name", "Quantity", "Price", "Subtotal"])
        table.setRowCount(len(items) + 1)  # extra row for grand total
        table.horizontalHeader().setStretchLastSection(True)
        table.setStyleSheet("""
            QTableWidget {
                background-color: #f9f9f9;
                border: 1px solid #ccc;
            }
            QTableWidget::item:selected {
                background-color: #2196F3;
                color: white;
            }
        """)

        grand_total = 0
        for row_idx, (item_name, qty, price) in enumerate(items):
            subtotal = qty * price
            grand_total += subtotal
            table.setItem(row_idx, 0, QTableWidgetItem(str(item_name)))
            table.setItem(row_idx, 1, QTableWidgetItem(str(qty)))
            table.setItem(row_idx, 2, QTableWidgetItem(str(price)))
            table.setItem(row_idx, 3, QTableWidgetItem(str(subtotal)))

        # Last row = Grand Total
        table.setItem(len(items), 2, QTableWidgetItem("Total"))
        table.setItem(len(items), 3, QTableWidgetItem(str(grand_total)))

    def reload_window(self):
        # Clear table rows and reload orders
        self.orders_table.setRowCount(0)
        self.load_orders()

