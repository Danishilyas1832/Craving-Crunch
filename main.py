# main.py (at project root)
import sys
from ui.login import LoginWindow   # your current entry window
from PyQt5.QtWidgets import QApplication

def main():
    app = QApplication(sys.argv)
    w = LoginWindow()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
