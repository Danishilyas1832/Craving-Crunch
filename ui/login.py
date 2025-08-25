# File: ui/login.py
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from models.user_model import check_user_credentials
from ui.dashboard import DashboardWindow


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login")
        self.setGeometry(600, 300, 300, 200)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Username field
        self.label_user = QLabel("Username")
        self.input_user = QLineEdit()
        layout.addWidget(self.label_user)
        layout.addWidget(self.input_user)

        # Password field
        self.label_pass = QLabel("Password")
        self.input_pass = QLineEdit()
        self.input_pass.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.label_pass)
        layout.addWidget(self.input_pass)

        # Login button
        self.btn_login = QPushButton("Login")
        self.btn_login.clicked.connect(self.handle_login)
        layout.addWidget(self.btn_login)

        self.setLayout(layout)

    def handle_login(self):
        username = self.input_user.text()
        password = self.input_pass.text()

        success, role = check_user_credentials(username, password)

        if success:
            QMessageBox.information(self, "Success", f"Welcome {username}!")
            self.open_dashboard(username, role)
        else:
            QMessageBox.warning(self, "Failed", "Invalid username or password")

    def open_dashboard(self, username, role):
        self.dashboard = DashboardWindow(username, role)
        self.dashboard.show()
        self.close()  # Close login window


# --- Run App ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec_())
