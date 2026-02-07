"""
File logger worker thread for writing flight data to disk.
"""
from PyQt6.QtCore import QThread, pyqtSignal
from core.data_models import FlightData, FlightEvent
from pathlib import Path
import time
from queue import Queue, Empty
import config


class FileLoggerWorker(QThread):
    """
    Worker thread that writes flight data to JSON Lines files.
    """

    error_occurred = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data_queue = Queue()
        self.running = False
        self.current_file = None
        self.current_file_size = 0
        self.log_file_path = None

    def run(self):
        """
        Main thread loop.
        """
        self.running = True

        # Create initial log file
        self._create_new_log_file()

        while self.running:
            try:
                # Get data from queue with timeout
                item = self.data_queue.get(timeout=1.0)

                if isinstance(item, FlightData):
                    self._log_flight_data(item)
                elif isinstance(item, FlightEvent):
                    self._log_event(item)

            except Empty:
                continue
            except Exception as e:
                self.error_occurred.emit(f"Logging error: {str(e)}")

        # Close file on exit
        if self.current_file:
            self.current_file.close()

    def log_data(self, data: FlightData):
        """
        Add flight data to logging queue.
        """
        self.data_queue.put(data)

    def log_event(self, event: FlightEvent):
        """
        Add event to logging queue.
        """
        self.data_queue.put(event)

    def _create_new_log_file(self):
        """
        Create a new log file with timestamp.
        """
        if self.current_file:
            self.current_file.close()

        timestamp = time.strftime('%Y%m%d_%H%M%S')
        self.log_file_path = config.LOGS_DIR / f"flight_{timestamp}.jsonl"

        self.current_file = open(self.log_file_path, 'a', encoding='utf-8')
        self.current_file_size = 0

    def _log_flight_data(self, data: FlightData):
        """
        Write flight data to file.
        """
        if not self.current_file:
            return

        json_line = data.to_json() + '\n'
        self.current_file.write(json_line)
        self.current_file.flush()

        self.current_file_size += len(json_line.encode('utf-8'))

        # Check if file should be rotated
        if self.current_file_size >= config.LOG_FILE_MAX_SIZE:
            self._create_new_log_file()

    def _log_event(self, event: FlightEvent):
        """
        Write event to file.
        """
        if not self.current_file:
            return

        json_line = event.to_json() + '\n'
        self.current_file.write(json_line)
        self.current_file.flush()

        self.current_file_size += len(json_line.encode('utf-8'))

    def stop(self):
        """
        Stop the worker thread.
        """
        self.running = False
        self.wait()
