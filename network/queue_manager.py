"""
Queue manager for offline data persistence using persist-queue.
"""
from persistqueue import SQLiteQueue
from typing import Optional
import config
from pathlib import Path


class QueueManager:
    """
    Manages offline queue for flight data using SQLite backend.
    """

    def __init__(self, queue_path: Optional[Path] = None):
        """
        Initialize queue manager.

        Args:
            queue_path: Path to queue directory (defaults to config.QUEUE_DIR)
        """
        if queue_path is None:
            queue_path = config.QUEUE_DIR

        self.queue_path = queue_path
        self.queue = SQLiteQueue(
            str(queue_path),
            auto_commit=True,
            multithreading=True
        )

    def enqueue(self, data: dict) -> bool:
        """
        Add data to queue.

        Args:
            data: Dictionary to enqueue

        Returns:
            True if successful, False otherwise
        """
        try:
            # Check queue size and remove oldest if at max
            if self.get_queue_size() >= config.MAX_QUEUE_SIZE:
                try:
                    self.queue.get()  # Remove oldest
                except:
                    pass

            self.queue.put(data)
            return True

        except Exception as e:
            print(f"Error enqueueing data: {e}")
            return False

    def dequeue(self) -> Optional[dict]:
        """
        Remove and return next item from queue.

        Returns:
            Dictionary or None if queue is empty
        """
        try:
            if self.queue.size > 0:
                return self.queue.get()
            return None
        except Exception as e:
            print(f"Error dequeueing data: {e}")
            return None

    def get_queue_size(self) -> int:
        """
        Get current queue size.

        Returns:
            Number of items in queue
        """
        try:
            return self.queue.size
        except:
            return 0

    def clear(self):
        """
        Clear all items from queue.
        """
        try:
            while self.queue.size > 0:
                self.queue.get()
        except Exception as e:
            print(f"Error clearing queue: {e}")

    def close(self):
        """
        Close queue connection.
        """
        try:
            # persist-queue auto-commits, just need to clean up
            pass
        except:
            pass
