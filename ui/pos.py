from PyQt5.QtWidgets import QWidget, QVBoxLayout, QApplication, QHBoxLayout, QLabel, QPushButton, QComboBox, QLineEdit, QListWidget, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from models.inventory_model import get_all_items, add_menu_item
from models.order_model import save_order
from database.db import get_connection

class POSWidget(QWidget):
    def __init__(self, username, role):
        super().__init__()
        self.username = username
        self.role = role
        self.setWindowTitle("POS")
        screen = QApplication.primaryScreen().availableGeometry()
        self.setGeometry(0, 0, screen.width(), screen.height())
        self.cart = []
        self.total = 0
        self.items = []  # Local copy of items
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Point of Sale")
        title.setFont(QFont("Arial", 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # --- Add New Item Section (Admin/Manager only) ---
        if self.role in ["Admin", "Manager"]:
            add_item_layout = QHBoxLayout()
            self.new_item_name = QComboBox()
            self.new_item_name.setEditable(True)
            self.load_items_names()
            self.new_item_name.setFixedWidth(200)

            self.new_item_price = QLineEdit()
            self.new_item_price.setPlaceholderText("Price")
            self.new_item_price.setFixedWidth(100)

            self.new_item_stock = QLineEdit()
            self.new_item_stock.setPlaceholderText("Stock Qty")
            self.new_item_stock.setFixedWidth(100)

            self.btn_add_item = QPushButton("Add / Update Item")
            self.btn_add_item.clicked.connect(self.add_new_item)
            self.btn_add_item.setStyleSheet("background-color: #4CAF50; color: white; padding: 6px 12px; border-radius: 5px;")
            self.btn_add_item.setCursor(Qt.PointingHandCursor)

            add_item_layout.addWidget(self.new_item_name)
            add_item_layout.addWidget(self.new_item_price)
            add_item_layout.addWidget(self.new_item_stock)
            add_item_layout.addWidget(self.btn_add_item)
            layout.addLayout(add_item_layout)

        # --- Item selection for cart ---
        item_layout = QHBoxLayout()
        self.item_combo = QComboBox()
        self.item_combo.setFixedWidth(300)
        self.input_qty = QLineEdit()
        self.input_qty.setPlaceholderText("Quantity")
        self.input_qty.setFixedWidth(80)
        self.btn_add = QPushButton("Add to Cart")
        self.btn_add.clicked.connect(self.add_to_cart)
        self.btn_add.setStyleSheet("background-color: #2196F3; color: white; padding: 6px 12px; border-radius: 5px;")
        self.btn_add.setCursor(Qt.PointingHandCursor)

        item_layout.addWidget(self.item_combo)
        item_layout.addWidget(self.input_qty)
        item_layout.addWidget(self.btn_add)
        layout.addLayout(item_layout)

        self.load_items()  # Loads combo and updates self.items

        # --- Cart display ---
        cart_label = QLabel("Cart:")
        cart_label.setFont(QFont("Arial", 14))
        layout.addWidget(cart_label)

        self.cart_list = QListWidget()
        self.cart_list.setStyleSheet("""
            QListWidget {
                background-color: #f9f9f9;
                border: 1px solid #ccc;
                padding: 5px;
            }
        """)
        layout.addWidget(self.cart_list)

        # --- Total and checkout ---
        bottom_layout = QHBoxLayout()
        self.lbl_total = QLabel("Total: 0")
        self.lbl_total.setFont(QFont("Arial", 16, QFont.Bold))
        bottom_layout.addWidget(self.lbl_total)

        self.btn_checkout = QPushButton("Checkout")
        self.btn_checkout.clicked.connect(self.checkout)
        self.btn_checkout.setStyleSheet("background-color: #f44336; color: white; padding: 6px 12px; border-radius: 5px;")
        self.btn_checkout.setCursor(Qt.PointingHandCursor)
        bottom_layout.addWidget(self.btn_checkout)
        layout.addLayout(bottom_layout)

        self.setLayout(layout)
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
            }
            QLineEdit, QComboBox {
                padding: 5px;
                border: 1px solid #ccc;
                border-radius: 5px;
            }
        """)

    # -----------------------
    def load_items_names(self):
        items = get_all_items()
        self.new_item_name.clear()
        for name, _, _ in items:
            self.new_item_name.addItem(name)

    def load_items(self):
        """Load items from DB into the combo box and store actual names as userData"""
        db_items = get_all_items()
        self.items = db_items  # keep local copy

        self.item_combo.clear()  # reset combo box
        for name, price, stock in db_items:
            display_text = f"{name} ({price}) [Stock: {stock}]"
            self.item_combo.addItem(display_text, userData=name)  # store DB name

    # -----------------------
    def add_new_item(self):
        if self.role not in ["Admin", "Manager"]:
            QMessageBox.warning(self, "Access Denied", "Only Admin or Manager can add items")
            return

        name = self.new_item_name.currentText()
        try:
            price = float(self.new_item_price.text())
            stock = int(self.new_item_stock.text())
        except ValueError:
            QMessageBox.warning(self, "Error", "Enter valid price and stock")
            return

        if not name:
            QMessageBox.warning(self, "Error", "Enter item name")
            return

        add_menu_item(name, price, stock)

        # Refresh UI and local items
        self.items = get_all_items()
        self.load_items()
        self.load_items_names()

        self.new_item_name.setCurrentText("")
        self.new_item_price.clear()
        self.new_item_stock.clear()
        QMessageBox.information(self, "Success", f"Item '{name}' added/updated successfully")

    # -----------------------
    def add_to_cart(self):
        """Add selected item to cart"""
        item_name = self.item_combo.currentData()  # get original DB name
        if not item_name:
            QMessageBox.warning(self, "Error", "Invalid item selected")
            return

        try:
            qty = int(self.input_qty.text())
        except ValueError:
            QMessageBox.warning(self, "Error", "Quantity must be a number")
            return
        if qty <= 0:
            QMessageBox.warning(self, "Error", "Enter a valid quantity")
            return

        # Fetch fresh stock from DB
        db_items = get_all_items()
        db_dict = {name: (price, stock) for name, price, stock in db_items}

        if item_name not in db_dict:
            QMessageBox.warning(self, "Error", f"Selected item '{item_name}' not found in stock")
            return

        price, stock = db_dict[item_name]

        if qty > stock:
            QMessageBox.warning(self, "Error", f"Only {stock} in stock")
            return

        total_price = price * qty
        self.cart.append((item_name, qty, total_price))
        self.cart_list.addItem(f"{item_name} x{qty} = {total_price}")
        self.total += total_price
        self.lbl_total.setText(f"Total: {self.total}")
        self.input_qty.clear()

        # Refresh combo box
        self.load_items()

    # -----------------------
    def checkout(self):
        if not self.cart:
            QMessageBox.warning(self, "Error", "Cart is empty")
            return

        save_order(self.cart, self.total, self.username)

        # Update stock in DB
        conn = get_connection()
        cursor = conn.cursor()
        for item_name, qty, _ in self.cart:
            cursor.execute("UPDATE menu_items SET stock_qty = stock_qty - ? WHERE name = ?", (qty, item_name)
            )
        conn.commit()
        conn.close()

        QMessageBox.information(self, "Checkout", f"Order saved! Total: {self.total}")

        # Clear cart
        self.cart.clear()
        self.cart_list.clear()
        self.total = 0
        self.lbl_total.setText("Total: 0")

        # Reload fresh stock values from DB
        self.load_items()

