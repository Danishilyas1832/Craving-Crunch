from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QHBoxLayout, QMessageBox, QComboBox, QDateEdit
)
from PyQt5.QtCore import Qt, QDate
from models.salaries_mode import get_all_salaries, add_salary, delete_salary
from models.staff_model import get_all_staff

class SalariesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Salaries")
        self.setGeometry(400, 150, 800, 500)
        self.setup_ui()
        self.load_salaries()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Month selector
        self.month_selector = QDateEdit()
        self.month_selector.setDisplayFormat("MMMM yyyy")  # e.g., August 2025
        self.month_selector.setDate(QDate.currentDate())
        self.month_selector.setCalendarPopup(True)
        self.month_selector.dateChanged.connect(self.load_salaries)
        layout.addWidget(self.month_selector)

        # Salaries table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Staff Name", "Base Salary", "Bonus", "Deductions", "Net Salary", "Pay Date"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

        # Add/Update form
        form_layout = QHBoxLayout()
        self.staff_combo = QComboBox()
        self.load_staff_names()
        self.base_salary_input = QLineEdit()
        self.base_salary_input.setPlaceholderText("Base Salary")
        self.bonus_input = QLineEdit()
        self.bonus_input.setPlaceholderText("Bonus")
        self.deductions_input = QLineEdit()
        self.deductions_input.setPlaceholderText("Deductions")

        self.btn_add = QPushButton("Add Salary")
        self.btn_add.clicked.connect(self.add_salary_for_selected_month)

        form_layout.addWidget(self.staff_combo)
        form_layout.addWidget(self.base_salary_input)
        form_layout.addWidget(self.bonus_input)
        form_layout.addWidget(self.deductions_input)
        form_layout.addWidget(self.btn_add)
        layout.addLayout(form_layout)

        # Delete button
        self.btn_delete = QPushButton("Delete Selected")
        self.btn_delete.clicked.connect(self.delete_selected_salary)
        layout.addWidget(self.btn_delete)

        self.setLayout(layout)

    def load_staff_names(self):
        staff_list = get_all_staff()
        self.staff_combo.clear()
        for staff in staff_list:
            staff_id = staff[0]
            name = staff[1] if len(staff) > 1 else ""
            self.staff_combo.addItem(name, staff_id)

    def load_salaries(self):
        self.table.setRowCount(0)

        # Get selected month/year from calendar
        selected_date = self.month_selector.date()
        month = selected_date.month()
        year = selected_date.year()

        salaries = get_all_salaries(month, year)
        for row_idx, salary in enumerate(salaries):
            self.table.insertRow(row_idx)
            salary_id = salary[0]
            staff_id = salary[1]
            base = salary[2]
            bonus = salary[3]
            deductions = salary[4]
            net = salary[5]
            pay_date = salary[6] if len(salary) > 6 else ""

            self.table.setItem(row_idx, 0, QTableWidgetItem(str(salary_id)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(self.get_staff_name(staff_id)))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(base)))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(bonus)))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(deductions)))
            self.table.setItem(row_idx, 5, QTableWidgetItem(str(net)))
            self.table.setItem(row_idx, 6, QTableWidgetItem(pay_date))

    def get_staff_name(self, staff_id):
        staff_list = get_all_staff()
        for staff in staff_list:
            sid = staff[0]
            name = staff[1] if len(staff) > 1 else ""
            if sid == staff_id:
                return name
        return f"Unknown ({staff_id})"

    def add_salary_for_selected_month(self):
        staff_id = self.staff_combo.currentData()
        try:
            base_salary = float(self.base_salary_input.text())
            bonus = float(self.bonus_input.text() or 0)
            deductions = float(self.deductions_input.text() or 0)
        except ValueError:
            QMessageBox.warning(self, "Error", "Enter valid numbers for salary, bonus, and deductions")
            return

        # Set pay_date to first day of selected month
        selected_date = self.month_selector.date()
        pay_date = selected_date.toString("yyyy-MM-01")

        add_salary(staff_id, base_salary, bonus, deductions, pay_date)

        self.load_salaries()
        self.base_salary_input.clear()
        self.bonus_input.clear()
        self.deductions_input.clear()
        QMessageBox.information(self, "Success", f"Salary added for {selected_date.toString('MMMM yyyy')}")

    def delete_selected_salary(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Error", "Select a row to delete")
            return
        for idx in selected_rows:
            salary_id = int(self.table.item(idx.row(), 0).text())
            delete_salary(salary_id)
        self.load_salaries()
        QMessageBox.information(self, "Deleted", "Selected salary(s) deleted successfully")
