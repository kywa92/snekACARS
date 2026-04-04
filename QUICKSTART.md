# Quick Start Guide

## Prerequisites

1. **Python 3.8+** installed
2. **Microsoft Flight Simulator 2020/2024** installed
3. **Windows OS** (required for SimConnect)

## Installation Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- PyQt6 (GUI framework)
- SimConnect (MSFS interface)
- requests, beautifulsoup4, lxml (networking and parsing)
- persist-queue (offline data queue)
- python-dateutil (date utilities)

### 2. Verify Installation

Run the import test:

```bash
python test_imports.py
```

All checks should pass. If any fail, install the missing package manually:

```bash
pip install <package-name>
```

## Running the Application

### 1. Start MSFS

- Launch Microsoft Flight Simulator
- Load into a flight (any aircraft, any location)
- Wait until you're in the cockpit and the flight is loaded

### 2. Start snekACARS

```bash
python main.py
```

### 3. Login

- Enter your username and password for www.leapdyn.com
- Click "Login"

### 4. Main Window

Once logged in, you'll see:

**Status Bar (Top)**
- SimConnect: Connection status to MSFS
- Server: Connection status to upload server
- Queue: Number of items waiting to upload
- Last Update: Timestamp of last data poll

**Flight Data Panel**
- **Position**: Latitude, Longitude, Altitude
- **Movement**: Heading, Airspeed, Ground Speed, Vertical Speed
- **Status**: On Ground, Paused, Slew Active, Crashed

**Events Log**
- Shows recent events (crashes, landings, etc.)

## What the App Does

Every 10 seconds:
1. ✓ Polls MSFS for flight data
2. ✓ Updates GUI with latest information
3. ✓ Logs complete data to `data/logs/flight_YYYYMMDD_HHMMSS.jsonl`
4. ✓ Sends position/movement subset to server
5. ✓ Detects events (crash, pause, slew, landing)

If server is unreachable:
- Data is queued in `data/queue/` (SQLite database)
- Queue is automatically processed when connection restores
- Maximum 10,000 items in queue

## Troubleshooting

### SimConnect shows "Disconnected"

**Causes:**
- MSFS is not running
- Not loaded into a flight (still in menu)
- SimConnect not enabled in MSFS

**Solutions:**
1. Ensure MSFS is running and loaded into a flight
2. Check MSFS > Options > General > Developers > Enable Developer Mode
3. Restart the application

### Login fails

**Causes:**
- Invalid credentials
- No internet connection
- Server is down

**Solutions:**
1. Verify username/password are correct
2. Check internet connection
3. Try accessing www.leapdyn.com in a browser

### Server shows "Offline"

**Causes:**
- No internet connection
- Server is temporarily down
- Firewall blocking connection

**Solutions:**
1. Check internet connection
2. Data is being queued automatically - will upload when connection restores
3. Check firewall settings if issue persists

### High Queue Size

This is normal if the server has been unreachable for a while. The queue will automatically drain when the server comes back online. The app processes up to 50 items every 5 seconds when online.

## Testing Event Detection

### Test Crash Detection
1. In MSFS, crash your aircraft (fly into terrain, overspeed, etc.)
2. Event should appear in Events Log immediately

### Test Pause Detection
1. Press ESC or Ctrl+Pause to pause the sim
2. Event should appear within 10 seconds

### Test Slew Detection
1. Enable Developer Mode in MSFS
2. Open Developer Mode menu > Slew
3. Activate slew mode
4. Event should appear within 10 seconds

### Test Landing Detection
1. Land your aircraft
2. Event should appear with landing rate (vertical speed)
3. Negative values = descent rate (e.g., -200 ft/min = 200 ft/min descent)

## Data Files

### Local Logs
Location: `data/logs/flight_YYYYMMDD_HHMMSS.jsonl`

Format: JSON Lines (one JSON object per line)

Each line contains complete flight data:
```json
{"timestamp": 1234567890.123, "latitude": 47.1234, "longitude": -122.5678, ...}
```

Files rotate at 10MB.

### Queue Database
Location: `data/queue/*.db`

SQLite database managed automatically. Don't modify manually.

## Stopping the Application

Simply close the main window. The application will:
1. Stop all worker threads gracefully
2. Close SimConnect connection
3. Flush any pending log data
4. Save queue to disk

Data in the queue is safe and will be processed next time you run the app.

## Tips

- Keep MSFS running in the background - the app will reconnect automatically if connection is lost
- You can minimize the app - it will continue monitoring in the background
- Check `data/logs/` for historical flight data
- Queue size in thousands? Normal for long offline periods - will clear automatically

## Support

For issues or questions:
1. Check this guide first
2. Check README.md for detailed information
3. Verify all dependencies are installed (`python test_imports.py`)
4. Check MSFS is running and loaded into a flight
