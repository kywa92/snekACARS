"""
Simple test script to verify all imports work correctly.
"""
import sys

print("Testing imports...")

try:
    print("✓ Testing PyQt6...")
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import QThread, pyqtSignal
    print("  PyQt6 OK")
except ImportError as e:
    print(f"  ✗ PyQt6 FAILED: {e}")

try:
    print("✓ Testing SimConnect...")
    from SimConnect import SimConnect, AircraftRequests
    print("  SimConnect OK")
except ImportError as e:
    print(f"  ✗ SimConnect FAILED: {e}")

try:
    print("✓ Testing requests...")
    import requests
    print("  requests OK")
except ImportError as e:
    print(f"  ✗ requests FAILED: {e}")

try:
    print("✓ Testing BeautifulSoup...")
    from bs4 import BeautifulSoup
    print("  BeautifulSoup OK")
except ImportError as e:
    print(f"  ✗ BeautifulSoup FAILED: {e}")

try:
    print("✓ Testing persist-queue...")
    from persistqueue import SQLiteQueue
    print("  persist-queue OK")
except ImportError as e:
    print(f"  ✗ persist-queue FAILED: {e}")

print("\nTesting local modules...")

try:
    print("✓ Testing config...")
    import config
    print(f"  Config OK - App: {config.APP_NAME} v{config.APP_VERSION}")
except ImportError as e:
    print(f"  ✗ config FAILED: {e}")

try:
    print("✓ Testing core modules...")
    from core.data_models import FlightData, FlightEvent
    from core.auth_manager import AuthManager
    from core.simconnect_manager import SimConnectManager
    from core.event_detector import EventDetector
    print("  Core modules OK")
except ImportError as e:
    print(f"  ✗ Core modules FAILED: {e}")

try:
    print("✓ Testing network modules...")
    from network.api_client import ApiClient
    from network.queue_manager import QueueManager
    from network.network_monitor import NetworkMonitor
    print("  Network modules OK")
except ImportError as e:
    print(f"  ✗ Network modules FAILED: {e}")

try:
    print("✓ Testing worker modules...")
    from workers.simconnect_worker import SimConnectWorker
    from workers.file_logger_worker import FileLoggerWorker
    from workers.network_worker import NetworkWorker
    print("  Worker modules OK")
except ImportError as e:
    print(f"  ✗ Worker modules FAILED: {e}")

try:
    print("✓ Testing GUI modules...")
    from gui.login_window import LoginWindow
    from gui.main_window import MainWindow
    from gui.status_widget import StatusWidget
    from gui.flight_data_widget import FlightDataWidget
    print("  GUI modules OK")
except ImportError as e:
    print(f"  ✗ GUI modules FAILED: {e}")

print("\n" + "="*50)
print("Import test complete!")
print("="*50)
