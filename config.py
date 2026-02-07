"""
Configuration constants for snekACARS application.
"""
import os
from pathlib import Path

# Application Info
APP_NAME = "snekACARS"
APP_VERSION = "1.0.0"

# Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = DATA_DIR / "logs"
QUEUE_DIR = DATA_DIR / "queue"

# Ensure directories exist
LOGS_DIR.mkdir(parents=True, exist_ok=True)
QUEUE_DIR.mkdir(parents=True, exist_ok=True)

# Server Configuration
LOGIN_URL = "http://www.leapdyn.com/acarslogin"
DATA_UPLOAD_URL = "http://www.leapdyn.com/acarsdata"

# SimConnect Configuration
SIMCONNECT_POLL_INTERVAL = 10000  # milliseconds (10 seconds)

# Network Configuration
NETWORK_CHECK_INTERVAL = 30000  # milliseconds (30 seconds)
NETWORK_TIMEOUT = 10  # seconds
MAX_RETRIES = 3
RETRY_BACKOFF = 2  # exponential backoff factor

# Queue Configuration
MAX_QUEUE_SIZE = 10000
QUEUE_BATCH_SIZE = 50  # process this many items at once when online

# Logging Configuration
LOG_FILE_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_ROTATION_COUNT = 5

# SimConnect Variables to Request
SIMCONNECT_VARS = [
    "PLANE_LATITUDE",
    "PLANE_LONGITUDE",
    "PLANE_ALTITUDE",
    "HEADING_INDICATOR",
    "VERTICAL_SPEED",
    "AIRSPEED_INDICATED",
    "GROUND_VELOCITY",
    "SIM_ON_GROUND",
    "CRASH_FLAG",
    "IS_SLEW_ACTIVE",
    "SIMULATION_RATE",
]

# GUI Configuration
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
WINDOW_TITLE = f"{APP_NAME} v{APP_VERSION}"

# Status Colors
COLOR_CONNECTED = "#4CAF50"  # Green
COLOR_DISCONNECTED = "#F44336"  # Red
COLOR_WARNING = "#FFC107"  # Yellow
COLOR_NORMAL = "#000000"  # Black
