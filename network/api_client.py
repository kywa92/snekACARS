"""
API client for sending data to server.
"""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Optional
import config


class ApiClient:
    """
    HTTP client for sending flight data to server.
    """

    def __init__(self, session: requests.Session):
        """
        Initialize API client with authenticated session.

        Args:
            session: Authenticated requests.Session from AuthManager
        """
        self.session = session

        # Configure retry strategy
        retry_strategy = Retry(
            total=config.MAX_RETRIES,
            backoff_factor=config.RETRY_BACKOFF,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def send_flight_data(self, data: dict) -> tuple[bool, Optional[str]]:
        """
        Send flight data to server.

        Args:
            data: Dictionary containing flight data

        Returns:
            Tuple of (success, error_message)
        """
        try:
            response = self.session.post(
                config.DATA_UPLOAD_URL,
                json=data,
                timeout=config.NETWORK_TIMEOUT
            )

            if response.status_code == 200:
                return True, None
            else:
                return False, f"Server returned status {response.status_code}"

        except requests.exceptions.Timeout:
            return False, "Request timeout"
        except requests.exceptions.ConnectionError:
            return False, "Connection error"
        except Exception as e:
            return False, f"Upload failed: {str(e)}"

    def test_connection(self) -> bool:
        """
        Test if server is reachable.

        Returns:
            True if server is reachable, False otherwise
        """
        try:
            response = self.session.head(
                config.DATA_UPLOAD_URL,
                timeout=config.NETWORK_TIMEOUT
            )
            return response.status_code in [200, 404, 405]  # Any response means server is reachable
        except:
            return False
