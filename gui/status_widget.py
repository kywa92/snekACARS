"""
Status widget displaying connection states and statistics.
"""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QGroupBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import config
import time


class StatusWidget(QWidget):
    """
    Widget displaying connection status indicators.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        """
        Initialize the user interface.
        """
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)

        # SimConnect status
        simconnect_group = QGroupBox("SimConnect")
        simconnect_layout = QHBoxLayout()
        self.simconnect_status = QLabel("Disconnected")
        self.simconnect_status.setStyleSheet(f"color: {config.COLOR_DISCONNECTED}; font-weight: bold;")
        simconnect_layout.addWidget(self.simconnect_status)
        simconnect_group.setLayout(simconnect_layout)
        layout.addWidget(simconnect_group)

        # Server status
        server_group = QGroupBox("Server")
        server_layout = QHBoxLayout()
        self.server_status = QLabel("Offline")
        self.server_status.setStyleSheet(f"color: {config.COLOR_WARNING}; font-weight: bold;")
        server_layout.addWidget(self.server_status)
        server_group.setLayout(server_layout)
        layout.addWidget(server_group)

        # Queue size
        queue_group = QGroupBox("Queue")
        queue_layout = QHBoxLayout()
        self.queue_label = QLabel("0 items")
        queue_layout.addWidget(self.queue_label)
        queue_group.setLayout(queue_layout)
        layout.addWidget(queue_group)

        # Last update
        update_group = QGroupBox("Last Update")
        update_layout = QHBoxLayout()
        self.last_update_label = QLabel("Never")
        update_layout.addWidget(self.last_update_label)
        update_group.setLayout(update_layout)
        layout.addWidget(update_group)

        layout.addStretch()

        self.setLayout(layout)

    def set_simconnect_status(self, connected: bool):
        """
        Update SimConnect connection status.
        """
        if connected:
            self.simconnect_status.setText("Connected")
            self.simconnect_status.setStyleSheet(f"color: {config.COLOR_CONNECTED}; font-weight: bold;")
        else:
            self.simconnect_status.setText("Disconnected")
            self.simconnect_status.setStyleSheet(f"color: {config.COLOR_DISCONNECTED}; font-weight: bold;")

    def set_server_status(self, online: bool):
        """
        Update server connection status.
        """
        if online:
            self.server_status.setText("Online")
            self.server_status.setStyleSheet(f"color: {config.COLOR_CONNECTED}; font-weight: bold;")
        else:
            self.server_status.setText("Offline")
            self.server_status.setStyleSheet(f"color: {config.COLOR_WARNING}; font-weight: bold;")

    def set_queue_size(self, size: int):
        """
        Update queue size display.
        """
        self.queue_label.setText(f"{size} items")

        if size > 0:
            self.queue_label.setStyleSheet(f"color: {config.COLOR_WARNING}; font-weight: bold;")
        else:
            self.queue_label.setStyleSheet(f"color: {config.COLOR_NORMAL};")

    def update_last_update_time(self):
        """
        Update the last update timestamp.
        """
        current_time = time.strftime('%H:%M:%S')
        self.last_update_label.setText(current_time)
