"""
snekACARS - PyQt Flight Simulator ACARS Application
Main entry point for the application.
"""
import sys
from PyQt6.QtWidgets import QApplication
from gui.login_window import LoginWindow
from gui.main_window import MainWindow


def main():
    """
    Main application entry point.
    """
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("snekACARS")
    app.setOrganizationName("snekACARS")

    # Show login window
    login_window = LoginWindow()

    def on_login_success(user_data):
        """
        Handle successful login.
        """
        # Get authenticated auth manager
        auth_manager = login_window.get_auth_manager()

        # Create and show main window
        main_window = MainWindow(auth_manager, user_data)
        main_window.show()

    login_window.login_successful.connect(on_login_success)

    # Show login window and wait for result
    if login_window.exec():
        # Login successful, main window is now shown
        sys.exit(app.exec())
    else:
        # Login cancelled
        sys.exit(0)


if __name__ == "__main__":
    main()
