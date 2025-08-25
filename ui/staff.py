from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QComboBox, QHBoxLayout, QMessageBox
)
from PyQt5.QtGui import QFont
from models.staff_model import init_staff_table, get_all_staff, add_or_update_staff, delete_staff

class StaffWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Staff Management")
        self.setGeometry(400, 150, 600, 400)
        init_staff_table()
        self.setup_ui()
        self.load_staff()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Role"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

        # Form
        form_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Staff Name")
        self.role_input = QComboBox()
        self.role_input.addItems(["Admin", "Manager", "Cashier"])
        self.btn_add_update = QPushButton("Add / Update")
        self.btn_add_update.clicked.connect(self.add_or_update_staff)
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(self.role_input)
        form_layout.addWidget(self.btn_add_update)
        layout.addLayout(form_layout)

        # Delete
        self.btn_delete = QPushButton("Delete Selected")
        self.btn_delete.clicked.connect(self.delete_selected_staff)
        layout.addWidget(self.btn_delete)

        self.setLayout(layout)

    def load_staff(self):
        self.table.setRowCount(0)
        staff_list = get_all_staff()  # returns (id, name, role)
        for row_idx, (staff_id, name, role) in enumerate(staff_list):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(staff_id)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(name))
            self.table.setItem(row_idx, 2, QTableWidgetItem(role))

    def add_or_update_staff(self):
        selected_rows = self.table.selectionModel().selectedRows()
        staff_id = int(self.table.item(selected_rows[0].row(), 0).text()) if selected_rows else None
        name = self.name_input.text().strip()
        role = self.role_input.currentText()
        if not name:
            QMessageBox.warning(self, "Error", "Enter staff name")
            return

        # Correct order: name, role, staff_id
        add_or_update_staff(name, role, staff_id)

        self.name_input.clear()
        self.load_staff()
        QMessageBox.information(self, "Success", "Staff added/updated successfully")

    def delete_selected_staff(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Error", "Select a staff to delete")
            return
        for idx in selected_rows:
            staff_id = int(self.table.item(idx.row(), 0).text())
            delete_staff(staff_id)
        self.load_staff()
        QMessageBox.information(self, "Deleted", "Selected staff deleted successfully")
