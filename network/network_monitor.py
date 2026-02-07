"""
Network connectivity monitor.
"""
from PyQt6.QtCore import QObject, QTimer, pyqtSignal
import requests
import config


class NetworkMonitor(QObject):
    """
    Monitors network connectivity and emits signals on status changes.
    """

    online = pyqtSignal()
    offline = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_online = True
        self.timer = QTimer()
        self.timer.timeout.connect(self._check_connectivity)

    def start(self):
        """
        Start monitoring network connectivity.
        """
        self.timer.start(config.NETWORK_CHECK_INTERVAL)
        self._check_connectivity()  # Check immediately

    def stop(self):
        """
        Stop monitoring.
        """
        self.timer.stop()

    def _check_connectivity(self):
        """
        Check if we can reach the server.
        """
        try:
            response = requests.head(
                config.DATA_UPLOAD_URL,
                timeout=config.NETWORK_TIMEOUT
            )
            new_status = response.status_code in [200, 404, 405]
        except:
            new_status = False

        # Emit signal only on status change
        if new_status != self.is_online:
            self.is_online = new_status
            if new_status:
                self.online.emit()
            else:
                self.offline.emit()

    def check_online(self) -> bool:
        """
        Get current online status.

        Returns:
            True if online, False otherwise
        """
        return self.is_online
