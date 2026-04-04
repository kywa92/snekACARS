# snekACARS Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          snekACARS Application                          │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                            EXTERNAL SYSTEMS                             │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────────┐      ┌──────────────────┐      ┌──────────────┐ │
│  │  www.leapdyn.com │      │  MSFS 2020/2024  │      │  Local Disk  │ │
│  │   (Auth + Data)  │      │   (SimConnect)   │      │   (Logs)     │ │
│  └────────┬─────────┘      └────────┬─────────┘      └──────┬───────┘ │
│           │                         │                       │         │
└───────────┼─────────────────────────┼───────────────────────┼─────────┘
            │                         │                       │
            │ HTTP POST               │ SimConnect API        │ File I/O
            │ (Login/Data)            │ (Flight Variables)    │ (JSON Lines)
            │                         │                       │
┌───────────┼─────────────────────────┼───────────────────────┼─────────┐
│           │                         │                       │         │
│           ▼                         ▼                       ▼         │
│  ┌────────────────┐      ┌──────────────────┐      ┌──────────────┐  │
│  │  AuthManager   │      │ SimConnectManager│      │ QueueManager │  │
│  │                │      │                  │      │              │  │
│  │ - login()      │      │ - connect()      │      │ - enqueue()  │  │
│  │ - logout()     │      │ - get_data()     │      │ - dequeue()  │  │
│  │ - session      │      │ - reconnect()    │      │ - SQLite DB  │  │
│  └───────┬────────┘      └─────────┬────────┘      └──────┬───────┘  │
│          │                         │                       │         │
│          │                         │                       │         │
└──────────┼─────────────────────────┼───────────────────────┼─────────┘
           │                         │                       │
           │                         │                       │
┌──────────┼─────────────────────────┼───────────────────────┼─────────┐
│          │   WORKER THREADS (QThread)                      │         │
├──────────┼─────────────────────────┼───────────────────────┼─────────┤
│          │                         │                       │         │
│          │       ┌─────────────────┴────────┐              │         │
│          │       │  SimConnectWorker        │              │         │
│          │       │  ┌────────────────────┐  │              │         │
│          │       │  │ QTimer (10 sec)    │  │              │         │
│          │       │  │ - poll data        │  │              │         │
│          │       │  │ - detect events    │  │              │         │
│          │       │  │ - emit signals     │  │              │         │
│          │       │  └────────────────────┘  │              │         │
│          │       └──────────┬───────────────┘              │         │
│          │                  │                              │         │
│          │                  │ signals                      │         │
│          │                  │ (data_received,              │         │
│          │                  │  events_detected)            │         │
│          │                  │                              │         │
│          │                  ▼                              │         │
│          │       ┌──────────────────────┐                 │         │
│          │       │   EventDetector      │                 │         │
│          │       │ - detect_crash()     │                 │         │
│          │       │ - detect_pause()     │                 │         │
│          │       │ - detect_slew()      │                 │         │
│          │       │ - detect_landing()   │                 │         │
│          │       └──────────┬───────────┘                 │         │
│          │                  │                              │         │
│          │                  ▼                              │         │
│          │       ┌──────────────────────────────────────┐ │         │
│          │       │      FlightData (dataclass)          │ │         │
│          │       │ - timestamp, lat, lon, alt           │ │         │
│          │       │ - heading, speeds, vs                │ │         │
│          │       │ - on_ground, crashed, paused, slew   │ │         │
│          │       └──────────┬───────────────────────────┘ │         │
│          │                  │                              │         │
│          │         ┌────────┴────────┬────────────────┐   │         │
│          │         │                 │                │   │         │
│          │         ▼                 ▼                ▼   │         │
│          │  ┌──────────────┐ ┌──────────────┐ ┌─────────────────┐ │
│          │  │FileLogger    │ │NetworkWorker │ │ NetworkMonitor  │ │
│          │  │Worker        │ │              │ │                 │ │
│          ├──│- log_data()  │ │- upload()    │ │- check online   │ │
│          │  │- rotate logs │ │- queue if    │ │  (30 sec)       │ │
│          │  │- JSON Lines  │ │  offline     │ │- emit signals   │ │
│          │  └──────┬───────┘ └──────┬───────┘ └────────┬────────┘ │
│          │         │                │                   │         │
└──────────┼─────────┼────────────────┼───────────────────┼─────────┘
           │         │                │                   │
           │         │                │                   │
┌──────────┼─────────┼────────────────┼───────────────────┼─────────┐
│          │    GUI LAYER (Qt Main Thread)               │         │
├──────────┼─────────┼────────────────┼───────────────────┼─────────┤
│          │         │                │                   │         │
│   ┌──────▼─────────▼────────────────▼───────────────────▼──────┐  │
│   │                    MainWindow                              │  │
│   │  ┌─────────────────────────────────────────────────────┐   │  │
│   │  │           StatusWidget                              │   │  │
│   │  │  [SimConnect: ●] [Server: ●] [Queue: 0] [Update: --]│   │  │
│   │  └─────────────────────────────────────────────────────┘   │  │
│   │                                                             │  │
│   │  ┌─────────────────────────────────────────────────────┐   │  │
│   │  │         FlightDataWidget                            │   │  │
│   │  │  ┌──────────┐ ┌───────────┐ ┌──────────┐           │   │  │
│   │  │  │ Position │ │ Movement  │ │  Status  │           │   │  │
│   │  │  │ Lat/Lon  │ │ Spd/Head  │ │ Ground/  │           │   │  │
│   │  │  │ Altitude │ │ Vert Spd  │ │ Crashed  │           │   │  │
│   │  │  └──────────┘ └───────────┘ └──────────┘           │   │  │
│   │  │  ┌─────────────────────────────────────┐           │   │  │
│   │  │  │     Recent Events Log               │           │   │  │
│   │  │  │ [12:34:56] LANDING (v/s: -200)      │           │   │  │
│   │  │  │ [12:30:15] PAUSE                    │           │   │  │
│   │  │  └─────────────────────────────────────┘           │   │  │
│   │  └─────────────────────────────────────────────────────┘   │  │
│   └─────────────────────────────────────────────────────────────┘  │
│                                                                    │
│   ┌─────────────────────────────────────────────────────────────┐ │
│   │                     LoginWindow                             │ │
│   │   Username: [____________]   (initial screen)               │ │
│   │   Password: [____________]                                  │ │
│   │            [  Login  ]                                      │ │
│   └─────────────────────────────────────────────────────────────┘ │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Authentication Flow
```
User → LoginWindow → AuthManager → HTTP POST → www.leapdyn.com
                                      ↓
                                 Parse HTML
                                      ↓
                                  User Data
                                      ↓
                                 MainWindow
```

### Data Collection Flow (Every 10 seconds)
```
QTimer → SimConnectWorker → SimConnectManager → MSFS (SimConnect)
              ↓                                      ↑
         FlightData ←──────────────────────────────┘
              ↓
        EventDetector → FlightEvent[]
              ↓
         MainWindow (signals)
              ↓
    ┌─────────┼─────────────┐
    ▼         ▼             ▼
FlightData  Network    FileLogger
Widget      Worker      Worker
              ↓             ↓
         QueueManager   JSON Lines
         (if offline)    Files
              ↓
         Server Upload
         (when online)
```

## Component Responsibilities

### Core Layer
| Component | Responsibility |
|-----------|---------------|
| `AuthManager` | User authentication, session management |
| `SimConnectManager` | SimConnect interface, data retrieval |
| `EventDetector` | State-based event detection |
| `FlightData` | Data model for flight information |
| `FlightEvent` | Data model for detected events |

### GUI Layer
| Component | Responsibility |
|-----------|---------------|
| `LoginWindow` | User authentication interface |
| `MainWindow` | Main app window, worker coordination |
| `StatusWidget` | Connection status display |
| `FlightDataWidget` | Real-time data display, events log |

### Worker Layer
| Component | Responsibility |
|-----------|---------------|
| `SimConnectWorker` | 10-second polling loop, signal emission |
| `FileLoggerWorker` | Async file writing, log rotation |
| `NetworkWorker` | Upload/queue management, batch processing |

### Network Layer
| Component | Responsibility |
|-----------|---------------|
| `ApiClient` | HTTP client, retry logic |
| `QueueManager` | Persistent queue, SQLite backend |
| `NetworkMonitor` | Connectivity checks, status signals |

## Threading Model

```
Main Thread (GUI)
├── LoginWindow
└── MainWindow
    ├── StatusWidget
    └── FlightDataWidget

Worker Thread 1: SimConnectWorker
├── QTimer (10 sec interval)
├── SimConnectManager.get_flight_data()
└── EventDetector.process_flight_data()

Worker Thread 2: FileLoggerWorker
├── Queue consumer
└── JSON Lines writer

Worker Thread 3: NetworkWorker
├── Queue consumer
├── ApiClient.send_flight_data()
└── QueueManager (offline handling)

Worker Thread 4: NetworkMonitor
└── QTimer (30 sec interval)
```

## Signal/Slot Communication

```
SimConnectWorker
├── data_received(FlightData) ────────────┐
├── events_detected(list) ────────────────┼─► MainWindow
└── connection_changed(bool) ─────────────┘      │
                                                 ├─► FlightDataWidget.update()
FileLoggerWorker                                 ├─► StatusWidget.update()
└── error_occurred(str) ──────────────────┐      └─► Events log
                                          │
NetworkWorker                             │
├── upload_success() ─────────────────────┤
├── upload_failed(str) ───────────────────┼─► MainWindow
├── queue_size_changed(int) ──────────────┤      │
└── error_occurred(str) ──────────────────┘      └─► StatusBar

NetworkMonitor
├── online() ─────────────────────────────┐
└── offline() ────────────────────────────┼─► MainWindow
                                          │      │
                                          │      ├─► StatusWidget.set_server_status()
                                          │      └─► NetworkWorker.set_online_status()
                                          └─────────────────────────────────────────
```

## Data Storage

### Local Logs (data/logs/)
- **Format**: JSON Lines (.jsonl)
- **Content**: Complete FlightData + FlightEvent objects
- **Rotation**: 10MB per file
- **Naming**: `flight_YYYYMMDD_HHMMSS.jsonl`

### Queue (data/queue/)
- **Format**: SQLite database
- **Content**: FlightData.get_server_subset() dictionaries
- **Size**: Max 10,000 items
- **Persistence**: Survives crashes

## Error Handling Strategy

| Component | Error Scenario | Handling |
|-----------|---------------|----------|
| SimConnect | Connection lost | Auto-reconnect, emit signal |
| Network | Upload fails | Queue data, emit signal |
| Network | Server offline | Queue all data, monitor for online |
| File Logger | Disk full | Emit error signal, continue operation |
| Authentication | Invalid credentials | Show error dialog, retry |
| Queue | Overflow (>10k) | Discard oldest, continue |

## Configuration Points

All configurable via `config.py`:

- Server URLs (login, data upload)
- Poll intervals (SimConnect: 10s, Network: 30s)
- Queue limits (10,000 items, 50 batch size)
- File rotation (10MB, 5 files)
- Network timeouts (10s, 3 retries)
- GUI dimensions (800x600)
- Status colors (green/red/yellow)

## Extension Points

### Adding New Variables
1. Add to `config.SIMCONNECT_VARS`
2. Update `FlightData.from_simconnect()`
3. Add display in `FlightDataWidget`

### Adding New Events
1. Add detection method in `EventDetector`
2. Call from `process_flight_data()`
3. Auto-displays in GUI

### Adding New Upload Endpoints
1. Add URL to `config.py`
2. Add method in `ApiClient`
3. Call from `NetworkWorker`

### Custom Data Processing
1. Subclass `FlightData`
2. Override `get_server_subset()`
3. Implement custom logic

## Performance Characteristics

- **CPU**: Low (~1-2% during polling)
- **Memory**: ~50-100MB base, ~200MB with queue
- **Network**: ~1KB upload every 10 seconds
- **Disk**: ~1MB/hour of flight time (varies with activity)
- **Threads**: 4 worker threads + main GUI thread
- **Latency**: 10-second max delay on data updates

## Security Considerations

- Passwords transmitted over HTTP (configurable)
- Session cookies stored in memory only
- Local logs contain complete flight data
- No encryption on local storage
- Queue database unencrypted

**Recommendations:**
- Use HTTPS URLs in production
- Encrypt sensitive logs if needed
- Secure `data/` directory permissions
