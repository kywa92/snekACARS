"""
Network worker thread for uploading data to server.
"""
from PyQt6.QtCore import QThread, pyqtSignal, QTimer
from core.data_models import FlightData
from network.api_client import ApiClient
from network.queue_manager import QueueManager
from queue import Queue, Empty
import config


class NetworkWorker(QThread):
    """
    Worker thread that uploads data to server or queues when offline.
    """

    upload_success = pyqtSignal()
    upload_failed = pyqtSignal(str)
    queue_size_changed = pyqtSignal(int)
    error_occurred = pyqtSignal(str)

    def __init__(self, api_client: ApiClient, parent=None):
        super().__init__(parent)
        self.api_client = api_client
        self.queue_manager = QueueManager()
        self.data_queue = Queue()
        self.running = False
        self.is_online = True
        self.process_queue_timer = None

    def run(self):
        """
        Main thread loop.
        """
        self.running = True

        # Set up timer to process queue
        self.process_queue_timer = QTimer()
        self.process_queue_timer.timeout.connect(self._process_queue)
        self.process_queue_timer.start(5000)  # Process queue every 5 seconds

        while self.running:
            try:
                # Get data from queue with timeout
                data = self.data_queue.get(timeout=1.0)
                self._handle_data(data)

            except Empty:
                continue
            except Exception as e:
                self.error_occurred.emit(f"Network error: {str(e)}")

    def upload_data(self, flight_data: FlightData):
        """
        Add data to upload queue.
        """
        self.data_queue.put(flight_data)

    def set_online_status(self, is_online: bool):
        """
        Update online status.
        """
        self.is_online = is_online

        # If we just came online, trigger queue processing
        if is_online:
            self._process_queue()

    def _handle_data(self, flight_data: FlightData):
        """
        Handle uploading or queuing data.
        """
        data = flight_data.get_server_subset()

        if self.is_online:
            # Try to send directly
            success, error = self.api_client.send_flight_data(data)

            if success:
                self.upload_success.emit()
            else:
                # Failed to send, add to queue
                self.queue_manager.enqueue(data)
                self.queue_size_changed.emit(self.queue_manager.get_queue_size())
                self.upload_failed.emit(error or "Upload failed")
        else:
            # Offline, add to queue
            self.queue_manager.enqueue(data)
            self.queue_size_changed.emit(self.queue_manager.get_queue_size())

    def _process_queue(self):
        """
        Process queued data when online.
        """
        if not self.is_online or not self.running:
            return

        processed = 0
        max_batch = config.QUEUE_BATCH_SIZE

        while processed < max_batch:
            data = self.queue_manager.dequeue()

            if data is None:
                break

            success, error = self.api_client.send_flight_data(data)

            if success:
                processed += 1
            else:
                # Re-queue and stop processing
                self.queue_manager.enqueue(data)
                break

        if processed > 0:
            self.queue_size_changed.emit(self.queue_manager.get_queue_size())

    def get_queue_size(self) -> int:
        """
        Get current queue size.
        """
        return self.queue_manager.get_queue_size()

    def stop(self):
        """
        Stop the worker thread.
        """
        self.running = False

        if self.process_queue_timer:
            self.process_queue_timer.stop()

        self.queue_manager.close()
        self.wait()
