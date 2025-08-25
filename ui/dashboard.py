from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
from ui.pos import POSWidget
from ui.order_Detail import OrdersHistoryWidget
from ui.report import ReportsWidget
from ui.inventory import InventoryWidget
from ui.salaries import SalariesWidget
from ui.staff import StaffWidget

class DashboardWindow(QWidget):
    def __init__(self, username, role):
        super().__init__()
        self.username = username
        self.role = role
        self.setWindowTitle("Dashboard")
        self.setGeometry(160,40, 160, 50)
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # --- Logo ---
        logo_label = QLabel()
        pixmap = QPixmap("assets/logo.png")  # path to your logo image
        pixmap = pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo_label.setPixmap(pixmap)
        logo_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(logo_label)
        # --- Header with Logout ---
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(10)
        # Logout button
        self.btn_logout = QPushButton("Logout")
        self.btn_logout.setFont(QFont("Arial", 12, QFont.Bold))
        self.btn_logout.setCursor(Qt.PointingHandCursor)
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 6px 12px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        self.btn_logout.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn_logout.clicked.connect(self.logout)
        header_layout.addWidget(self.btn_logout, alignment=Qt.AlignRight)

        main_layout.addLayout(header_layout)

        # --- Header ---
        header_label = QLabel(f"Welcome, {self.username}! Role: {self.role}")
        header_label.setFont(QFont("Arial", 22, QFont.Bold))
        header_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header_label)

        # --- Navigation Buttons ---
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(15)

        self.btn_pos = self.create_nav_button("POS", "#4CAF50")
        self.btn_inventory = self.create_nav_button("Inventory", "#2196F3")
        self.btn_staff = self.create_nav_button("Staff", "#FF9800")
        self.btn_salaries = self.create_nav_button("Salaries", "#9C27B0")
        self.btn_orders_history = self.create_nav_button("Orders History", "#607D8B")
        self.btn_reports = self.create_nav_button("Reports", "#F44336")

        # Role-based access
        if self.role == "Cashier":
            self.btn_inventory.hide()
            self.btn_staff.hide()
            self.btn_salaries.hide()

        # Add buttons to layout
        for btn in [
            self.btn_pos, self.btn_inventory, self.btn_staff,
            self.btn_salaries, self.btn_orders_history, self.btn_reports
        ]:
            nav_layout.addWidget(btn)

        main_layout.addLayout(nav_layout)

        # --- Content Area ---
        self.content_layout = QVBoxLayout()
        main_layout.addLayout(self.content_layout, stretch=1)

        self.setLayout(main_layout)
        self.setStyleSheet("background-color: #f5f5f5;")

        # --- Connect Buttons ---
        self.btn_pos.clicked.connect(self.open_pos)
        self.btn_orders_history.clicked.connect(self.open_orders_history)
        self.btn_reports.clicked.connect(self.open_reports)
        self.btn_inventory.clicked.connect(self.open_inventory)
        self.btn_salaries.clicked.connect(self.open_salaries)
        self.btn_staff.clicked.connect(self.open_staff)

    def create_nav_button(self, text, color):
        btn = QPushButton(text)
        btn.setFont(QFont("Arial", 12, QFont.Bold))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #ffffff;
                color: {color};
                border: 2px solid {color};
            }}
        """)
        btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        return btn

    # --- Button Actions ---
    def open_pos(self):
        """Show POS inside dashboard"""
        self.clear_content()
        self.pos_widget = POSWidget(self.username, self.role)
        self.content_layout.addWidget(self.pos_widget)

    def clear_content(self):
        """Remove all widgets from content layout"""
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def open_orders_history(self):
        """Show Orders History inside dashboard"""
        self.clear_content()
        self.orders_widget = OrdersHistoryWidget()
        self.content_layout.addWidget(self.orders_widget)

    def open_reports(self):
        """Show Reports inside dashboard"""
        self.clear_content()
        self.reports_widget = ReportsWidget()
        self.content_layout.addWidget(self.reports_widget)
    def logout(self):
        from ui.login import LoginWindow  # import your login window
        self.close()  # Close current dashboard
        self.login_window = LoginWindow()
        self.login_window.show()

    def open_inventory(self):
        self.clear_content()
        self.inventory_widget = InventoryWidget()
        self.content_layout.addWidget(self.inventory_widget)

    def open_salaries(self):
        """Show Salaries inside dashboard"""
        self.clear_content()
        self.salaries_widget = SalariesWidget()
        self.content_layout.addWidget(self.salaries_widget)

    def open_staff(self):
        """Show Staff management inside dashboard"""
        self.clear_content()
        self.staff_widget = StaffWidget()
        self.content_layout.addWidget(self.staff_widget)

