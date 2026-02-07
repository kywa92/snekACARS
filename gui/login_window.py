"""
Login window for user authentication.
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QMessageBox)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont
from core.auth_manager import AuthManager
import config


class LoginWindow(QDialog):
    """
    Login dialog for user authentication.
    """

    login_successful = pyqtSignal(dict)  # Emits user_data on success

    def __init__(self, parent=None):
        super().__init__(parent)
        self.auth_manager = AuthManager()
        self.init_ui()

    def init_ui(self):
        """
        Initialize the user interface.
        """
        self.setWindowTitle("snekACARS - Login")
        self.setFixedSize(400, 250)

        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Title
        title_label = QLabel("snekACARS Login")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Subtitle
        subtitle_label = QLabel("Please enter your credentials")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle_label)

        layout.addSpacing(10)

        # Username field
        username_layout = QHBoxLayout()
        username_label = QLabel("Username:")
        username_label.setMinimumWidth(80)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        layout.addLayout(username_layout)

        # Password field
        password_layout = QHBoxLayout()
        password_label = QLabel("Password:")
        password_label.setMinimumWidth(80)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.returnPressed.connect(self.attempt_login)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        layout.addLayout(password_layout)

        layout.addSpacing(10)

        # Login button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        self.login_button = QPushButton("Login")
        self.login_button.setMinimumWidth(100)
        self.login_button.clicked.connect(self.attempt_login)
        button_layout.addWidget(self.login_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)

        layout.addStretch()

        self.setLayout(layout)

    def attempt_login(self):
        """
        Attempt to login with provided credentials.
        """
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Input Error",
                "Please enter both username and password."
            )
            return

        # Disable UI during login
        self.login_button.setEnabled(False)
        self.username_input.setEnabled(False)
        self.password_input.setEnabled(False)
        self.login_button.setText("Logging in...")

        # Attempt login
        success, user_data, error_message = self.auth_manager.login(username, password)

        # Re-enable UI
        self.login_button.setEnabled(True)
        self.username_input.setEnabled(True)
        self.password_input.setEnabled(True)
        self.login_button.setText("Login")

        if success:
            self.login_successful.emit(user_data)
            self.accept()
        else:
            QMessageBox.critical(
                self,
                "Login Failed",
                error_message or "Authentication failed. Please try again."
            )
            self.password_input.clear()
            self.password_input.setFocus()

    def get_auth_manager(self) -> AuthManager:
        """
        Get the authenticated AuthManager.
        """
        return self.auth_manager
