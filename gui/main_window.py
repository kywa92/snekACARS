"""
Main application window.
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QMenuBar,
                              QStatusBar, QMessageBox)
from PyQt6.QtCore import Qt
from gui.status_widget import StatusWidget
from gui.flight_data_widget import FlightDataWidget
from workers.simconnect_worker import SimConnectWorker
from workers.file_logger_worker import FileLoggerWorker
from workers.network_worker import NetworkWorker
from network.network_monitor import NetworkMonitor
from network.api_client import ApiClient
from core.auth_manager import AuthManager
import config


class MainWindow(QMainWindow):
    """
    Main application window with worker thread management.
    """

    def __init__(self, auth_manager: AuthManager, user_data: dict, parent=None):
        super().__init__(parent)
        self.auth_manager = auth_manager
        self.user_data = user_data

        # Workers
        self.simconnect_worker = None
        self.file_logger_worker = None
        self.network_worker = None
        self.network_monitor = None

        self.init_ui()
        self.start_workers()

    def init_ui(self):
        """
        Initialize the user interface.
        """
        self.setWindowTitle(config.WINDOW_TITLE)
        self.setMinimumSize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Status widget
        self.status_widget = StatusWidget()
        layout.addWidget(self.status_widget)

        # Flight data widget
        self.flight_data_widget = FlightDataWidget()
        layout.addWidget(self.flight_data_widget)

        central_widget.setLayout(layout)

        # Menu bar
        self.create_menu_bar()

        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready")

    def create_menu_bar(self):
        """
        Create application menu bar.
        """
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("File")

        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)

        # Help menu
        help_menu = menubar.addMenu("Help")

        about_action = help_menu.addAction("About")
        about_action.triggered.connect(self.show_about)

    def start_workers(self):
        """
        Start all worker threads.
        """
        # Create API client
        api_client = ApiClient(self.auth_manager.get_session())

        # Network monitor
        self.network_monitor = NetworkMonitor()
        self.network_monitor.online.connect(self.on_network_online)
        self.network_monitor.offline.connect(self.on_network_offline)
        self.network_monitor.start()

        # SimConnect worker
        self.simconnect_worker = SimConnectWorker()
        self.simconnect_worker.data_received.connect(self.on_data_received)
        self.simconnect_worker.events_detected.connect(self.on_events_detected)
        self.simconnect_worker.connection_changed.connect(self.on_simconnect_status_changed)
        self.simconnect_worker.error_occurred.connect(self.on_error)
        self.simconnect_worker.start()

        # File logger worker
        self.file_logger_worker = FileLoggerWorker()
        self.file_logger_worker.error_occurred.connect(self.on_error)
        self.file_logger_worker.start()

        # Network worker
        self.network_worker = NetworkWorker(api_client)
        self.network_worker.upload_success.connect(self.on_upload_success)
        self.network_worker.upload_failed.connect(self.on_upload_failed)
        self.network_worker.queue_size_changed.connect(self.on_queue_size_changed)
        self.network_worker.error_occurred.connect(self.on_error)
        self.network_worker.start()

        # Initialize queue size display
        self.status_widget.set_queue_size(self.network_worker.get_queue_size())

        self.statusBar.showMessage("Workers started, waiting for SimConnect...")

    def on_data_received(self, flight_data):
        """
        Handle new flight data from SimConnect.
        """
        # Update GUI
        self.flight_data_widget.update_flight_data(flight_data)
        self.status_widget.update_last_update_time()

        # Send to file logger
        self.file_logger_worker.log_data(flight_data)

        # Send to network worker
        self.network_worker.upload_data(flight_data)

        self.statusBar.showMessage(f"Data updated - Alt: {flight_data.altitude:.0f} ft, "
                                   f"Speed: {flight_data.ground_speed:.0f} kts")

    def on_events_detected(self, events):
        """
        Handle detected flight events.
        """
        for event in events:
            # Add to GUI
            self.flight_data_widget.add_event(event)

            # Log to file
            self.file_logger_worker.log_event(event)

            # Show in status bar
            self.statusBar.showMessage(f"Event detected: {event.event_type.upper()}", 5000)

    def on_simconnect_status_changed(self, connected: bool):
        """
        Handle SimConnect connection status change.
        """
        self.status_widget.set_simconnect_status(connected)

        if connected:
            self.statusBar.showMessage("Connected to SimConnect")
        else:
            self.statusBar.showMessage("Disconnected from SimConnect - attempting to reconnect...")

    def on_network_online(self):
        """
        Handle network coming online.
        """
        self.status_widget.set_server_status(True)
        self.network_worker.set_online_status(True)
        self.statusBar.showMessage("Server connection restored", 3000)

    def on_network_offline(self):
        """
        Handle network going offline.
        """
        self.status_widget.set_server_status(False)
        self.network_worker.set_online_status(False)
        self.statusBar.showMessage("Server offline - queuing data", 3000)

    def on_upload_success(self):
        """
        Handle successful data upload.
        """
        pass  # Silent success

    def on_upload_failed(self, error: str):
        """
        Handle failed data upload.
        """
        # Data is automatically queued, no need for user notification
        pass

    def on_queue_size_changed(self, size: int):
        """
        Handle queue size change.
        """
        self.status_widget.set_queue_size(size)

    def on_error(self, error_message: str):
        """
        Handle error messages from workers.
        """
        self.statusBar.showMessage(f"Error: {error_message}", 5000)

    def show_about(self):
        """
        Show about dialog.
        """
        QMessageBox.about(
            self,
            "About snekACARS",
            f"{config.APP_NAME} v{config.APP_VERSION}\n\n"
            "ACARS application for Microsoft Flight Simulator\n\n"
            "Monitors flight data and uploads to server"
        )

    def closeEvent(self, event):
        """
        Handle window close event.
        """
        # Stop all workers
        if self.network_monitor:
            self.network_monitor.stop()

        if self.simconnect_worker:
            self.simconnect_worker.stop()

        if self.file_logger_worker:
            self.file_logger_worker.stop()

        if self.network_worker:
            self.network_worker.stop()

        event.accept()
