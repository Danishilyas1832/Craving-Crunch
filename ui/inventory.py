# ui/inventory.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QLineEdit, QHBoxLayout, QMessageBox
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from models.inventory_model import get_all_items, add_menu_item, update_stock, delete_item  # <-- added delete_item

class InventoryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventory")
        self.setGeometry(400, 150, 800, 500)
        self.setup_ui()
        self.load_items()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Name", "Price", "Stock"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)  # allow selecting whole row
        layout.addWidget(self.table)

        # Add/Update section
        form_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Item Name")
        self.price_input = QLineEdit()
        self.price_input.setPlaceholderText("Price")
        self.stock_input = QLineEdit()
        self.stock_input.setPlaceholderText("Stock")
        self.btn_add = QPushButton("Add / Update")
        self.btn_add.clicked.connect(self.add_or_update_item)

        form_layout.addWidget(self.name_input)
        form_layout.addWidget(self.price_input)
        form_layout.addWidget(self.stock_input)
        form_layout.addWidget(self.btn_add)
        layout.addLayout(form_layout)

        # Delete button
        self.btn_delete = QPushButton("Delete Selected")
        self.btn_delete.clicked.connect(self.delete_selected_item)
        layout.addWidget(self.btn_delete)

        self.setLayout(layout)

    def load_items(self):
        self.table.setRowCount(0)
        items = get_all_items()
        for row_idx, (name, price, stock) in enumerate(items):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(name)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(price)))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(stock)))

    def add_or_update_item(self):
        name = self.name_input.text().strip()
        try:
            price = float(self.price_input.text())
            stock = int(self.stock_input.text())
        except ValueError:
            QMessageBox.warning(self, "Error", "Enter valid price and stock")
            return
        if not name:
            QMessageBox.warning(self, "Error", "Enter item name")
            return

        add_menu_item(name, price, stock)
        self.load_items()
        self.name_input.clear()
        self.price_input.clear()
        self.stock_input.clear()
        QMessageBox.information(self, "Success", f"Item '{name}' added/updated")

    def delete_selected_item(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Error", "Select a row to delete")
            return

        for idx in selected_rows:
            item_name = self.table.item(idx.row(), 0).text()
            delete_item(item_name)  # Call the model function to delete from DB
        self.load_items()
        QMessageBox.information(self, "Deleted", "Selected item(s) deleted successfully")
