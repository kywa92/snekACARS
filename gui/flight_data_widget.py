"""
Flight data widget displaying real-time aircraft information.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QGroupBox, QListWidget, QGridLayout)
from PyQt6.QtCore import Qt
from core.data_models import FlightData, FlightEvent


class FlightDataWidget(QWidget):
    """
    Widget displaying real-time flight data and events.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        """
        Initialize the user interface.
        """
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)

        # Data panels layout
        data_layout = QHBoxLayout()

        # Position group
        position_group = QGroupBox("Position")
        position_layout = QGridLayout()

        position_layout.addWidget(QLabel("Latitude:"), 0, 0)
        self.latitude_label = QLabel("0.0000")
        self.latitude_label.setStyleSheet("font-weight: bold;")
        position_layout.addWidget(self.latitude_label, 0, 1)

        position_layout.addWidget(QLabel("Longitude:"), 1, 0)
        self.longitude_label = QLabel("0.0000")
        self.longitude_label.setStyleSheet("font-weight: bold;")
        position_layout.addWidget(self.longitude_label, 1, 1)

        position_layout.addWidget(QLabel("Altitude:"), 2, 0)
        self.altitude_label = QLabel("0 ft")
        self.altitude_label.setStyleSheet("font-weight: bold;")
        position_layout.addWidget(self.altitude_label, 2, 1)

        position_group.setLayout(position_layout)
        data_layout.addWidget(position_group)

        # Movement group
        movement_group = QGroupBox("Movement")
        movement_layout = QGridLayout()

        movement_layout.addWidget(QLabel("Heading:"), 0, 0)
        self.heading_label = QLabel("0°")
        self.heading_label.setStyleSheet("font-weight: bold;")
        movement_layout.addWidget(self.heading_label, 0, 1)

        movement_layout.addWidget(QLabel("Airspeed:"), 1, 0)
        self.airspeed_label = QLabel("0 kts")
        self.airspeed_label.setStyleSheet("font-weight: bold;")
        movement_layout.addWidget(self.airspeed_label, 1, 1)

        movement_layout.addWidget(QLabel("Ground Speed:"), 2, 0)
        self.ground_speed_label = QLabel("0 kts")
        self.ground_speed_label.setStyleSheet("font-weight: bold;")
        movement_layout.addWidget(self.ground_speed_label, 2, 1)

        movement_layout.addWidget(QLabel("Vertical Speed:"), 3, 0)
        self.vertical_speed_label = QLabel("0 ft/min")
        self.vertical_speed_label.setStyleSheet("font-weight: bold;")
        movement_layout.addWidget(self.vertical_speed_label, 3, 1)

        movement_group.setLayout(movement_layout)
        data_layout.addWidget(movement_group)

        # Status group
        status_group = QGroupBox("Status")
        status_layout = QGridLayout()

        status_layout.addWidget(QLabel("On Ground:"), 0, 0)
        self.on_ground_label = QLabel("Yes")
        self.on_ground_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(self.on_ground_label, 0, 1)

        status_layout.addWidget(QLabel("Paused:"), 1, 0)
        self.paused_label = QLabel("No")
        self.paused_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(self.paused_label, 1, 1)

        status_layout.addWidget(QLabel("Slew Active:"), 2, 0)
        self.slew_label = QLabel("No")
        self.slew_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(self.slew_label, 2, 1)

        status_layout.addWidget(QLabel("Crashed:"), 3, 0)
        self.crashed_label = QLabel("No")
        self.crashed_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(self.crashed_label, 3, 1)

        status_group.setLayout(status_layout)
        data_layout.addWidget(status_group)

        main_layout.addLayout(data_layout)

        # Events list
        events_group = QGroupBox("Recent Events")
        events_layout = QVBoxLayout()
        self.events_list = QListWidget()
        self.events_list.setMaximumHeight(150)
        events_layout.addWidget(self.events_list)
        events_group.setLayout(events_layout)
        main_layout.addWidget(events_group)

        self.setLayout(main_layout)

    def update_flight_data(self, data: FlightData):
        """
        Update display with new flight data.
        """
        # Position
        self.latitude_label.setText(f"{data.latitude:.4f}")
        self.longitude_label.setText(f"{data.longitude:.4f}")
        self.altitude_label.setText(f"{data.altitude:.0f} ft")

        # Movement
        self.heading_label.setText(f"{data.heading:.0f}°")
        self.airspeed_label.setText(f"{data.airspeed:.0f} kts")
        self.ground_speed_label.setText(f"{data.ground_speed:.0f} kts")
        self.vertical_speed_label.setText(f"{data.vertical_speed:.0f} ft/min")

        # Status
        self.on_ground_label.setText("Yes" if data.on_ground else "No")
        self.paused_label.setText("Yes" if data.paused else "No")
        self.slew_label.setText("Yes" if data.slew_active else "No")
        self.crashed_label.setText("Yes" if data.crashed else "No")

        # Color code crashed status
        if data.crashed:
            self.crashed_label.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.crashed_label.setStyleSheet("font-weight: bold;")

    def add_event(self, event: FlightEvent):
        """
        Add an event to the events list.
        """
        self.events_list.insertItem(0, str(event))

        # Keep only last 50 events
        while self.events_list.count() > 50:
            self.events_list.takeItem(self.events_list.count() - 1)
