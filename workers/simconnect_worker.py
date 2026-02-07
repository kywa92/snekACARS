"""
SimConnect worker thread for polling flight data.
"""
from PyQt6.QtCore import QThread, pyqtSignal, QTimer
from core.simconnect_manager import SimConnectManager
from core.event_detector import EventDetector
from core.data_models import FlightData, FlightEvent
from typing import List
import config


class SimConnectWorker(QThread):
    """
    Worker thread that polls SimConnect every 10 seconds.
    """

    data_received = pyqtSignal(FlightData)
    events_detected = pyqtSignal(list)  # List[FlightEvent]
    connection_changed = pyqtSignal(bool)  # True = connected, False = disconnected
    error_occurred = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.simconnect_manager = SimConnectManager()
        self.event_detector = EventDetector()
        self.timer = None
        self.running = False

    def run(self):
        """
        Main thread loop.
        """
        self.running = True

        # Try to connect to SimConnect
        success, error = self.simconnect_manager.connect()
        if not success:
            self.connection_changed.emit(False)
            self.error_occurred.emit(error or "Failed to connect to SimConnect")
        else:
            self.connection_changed.emit(True)

        # Create timer for polling
        self.timer = QTimer()
        self.timer.timeout.connect(self._poll_data)
        self.timer.start(config.SIMCONNECT_POLL_INTERVAL)

        # Start event loop
        self.exec()

    def _poll_data(self):
        """
        Poll SimConnect for flight data.
        """
        if not self.running:
            return

        # Check if connected, try to reconnect if not
        if not self.simconnect_manager.is_connected:
            success, error = self.simconnect_manager.reconnect()
            if success:
                self.connection_changed.emit(True)
            else:
                self.connection_changed.emit(False)
                return

        # Get flight data
        flight_data = self.simconnect_manager.get_flight_data()

        if flight_data is None:
            # Connection lost
            self.connection_changed.emit(False)
            return

        # Detect events
        events = self.event_detector.process_flight_data(flight_data)

        # Emit signals
        self.data_received.emit(flight_data)

        if events:
            self.events_detected.emit(events)

    def stop(self):
        """
        Stop the worker thread.
        """
        self.running = False

        if self.timer:
            self.timer.stop()

        self.simconnect_manager.disconnect()
        self.quit()
        self.wait()
