# snekACARS

A PyQt6-based ACARS (Aircraft Communications Addressing and Reporting System) application for Microsoft Flight Simulator 2020/2024.

## Features

- **User Authentication**: Login via web form to www.leapdyn.com/acarslogin
- **Real-time Flight Data**: Connects to MSFS via SimConnect and polls data every 10 seconds
- **Live GUI Display**: Shows position, movement, and aircraft status in real-time
- **Dual Logging**: Sends data subset to server while logging complete data locally
- **Offline Queue**: Automatically queues data when connection is lost and uploads when restored
- **Event Detection**: Detects and logs crashes, pauses, slew mode, and landings with landing rate

## Requirements

- Python 3.8 or higher
- Microsoft Flight Simulator 2020 or 2024
- Windows OS (for SimConnect)
- Internet connection for authentication and data upload

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start Microsoft Flight Simulator and load into a flight

2. Run the application:
```bash
python main.py
```

3. Enter your credentials in the login window

4. The main window will appear showing:
   - Connection status (SimConnect, Server, Queue)
   - Real-time flight data (position, movement, status)
   - Recent events log

5. The application will:
   - Poll flight data every 10 seconds
   - Display updates in the GUI
   - Log full data to `data/logs/flight_TIMESTAMP.jsonl`
   - Send position/movement data to server
   - Queue data when offline and upload when connection restores

## Project Structure

```
snekACARS/
├── main.py                      # Application entry point
├── config.py                    # Configuration constants
├── requirements.txt             # Dependencies
├── gui/                         # PyQt6 UI components
│   ├── login_window.py          # Login form
│   ├── main_window.py           # Main application window
│   ├── status_widget.py         # Connection status display
│   └── flight_data_widget.py    # Flight data panel
├── core/                        # Business logic
│   ├── auth_manager.py          # Authentication handling
│   ├── simconnect_manager.py   # SimConnect interface
│   ├── data_models.py           # Data classes
│   └── event_detector.py        # Event detection
├── network/                     # Network layer
│   ├── api_client.py            # HTTP client
│   ├── queue_manager.py         # Offline queue
│   └── network_monitor.py       # Connectivity monitoring
├── workers/                     # QThread workers
│   ├── simconnect_worker.py    # SimConnect polling thread
│   ├── network_worker.py        # Upload thread
│   └── file_logger_worker.py   # Local logging thread
└── data/                        # Runtime data
    ├── logs/                    # Flight logs (JSON Lines)
    └── queue/                   # Persistent queue (SQLite)
```

## Flight Data Tracked

### Position
- Latitude/Longitude (degrees)
- Altitude (feet)

### Movement
- Heading (degrees)
- Indicated Airspeed (knots)
- Ground Speed (knots)
- Vertical Speed (feet per minute)

### Status
- On Ground (boolean)
- Crashed (boolean)
- Slew Mode Active (boolean)
- Paused (boolean)

## Event Detection

The application detects and logs the following flight events:

- **Crash**: When CRASH_FLAG transitions from false to true
- **Pause**: When simulation rate becomes 0
- **Slew**: When slew mode is activated
- **Landing**: When aircraft touches down (includes landing rate)

## Data Storage

### Local Logs
Complete flight data is logged to `data/logs/` in JSON Lines format:
- One JSON object per line
- Files rotate at 10MB
- Includes all tracked variables

### Offline Queue
When server is unreachable:
- Data is stored in SQLite queue at `data/queue/`
- Queue survives application crashes
- Maximum 10,000 items (oldest discarded on overflow)
- Automatically uploads when connection restored

### Server Upload
Position and movement data is sent to server:
- Timestamp, latitude, longitude, altitude
- Heading, speeds (airspeed, ground speed, vertical speed)

## Configuration

Edit `config.py` to customize:
- Server URLs
- Poll intervals
- Queue sizes
- File rotation settings
- GUI appearance

## Troubleshooting

### "Failed to connect to SimConnect"
- Ensure MSFS is running and loaded into a flight
- Check that SimConnect is enabled in MSFS settings
- Try restarting the application

### "Login Failed"
- Verify your username and password
- Check internet connection
- Ensure www.leapdyn.com is accessible

### "Server offline - queuing data"
- Normal behavior when server is unreachable
- Data will be queued and uploaded automatically when connection restores
- Check queue size in status panel

### High Queue Size
- Indicates prolonged server unavailability
- Data is safe in persistent queue
- Will upload automatically when server returns

## Development

### Adding New SimConnect Variables

1. Add variable name to `SIMCONNECT_VARS` in `config.py`
2. Update `FlightData.from_simconnect()` in `core/data_models.py`
3. Add display field in `gui/flight_data_widget.py`

### Adding New Events

1. Add detection method in `core/event_detector.py`
2. Call method from `process_flight_data()`
3. Events automatically appear in GUI and logs

## License

This project is provided as-is for educational and personal use.

## Credits

Built with:
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - GUI framework
- [Python-SimConnect](https://github.com/odwdinc/Python-SimConnect) - MSFS interface
- [persist-queue](https://github.com/peter-wangxu/persist-queue) - Offline queue
- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) - HTML parsing
