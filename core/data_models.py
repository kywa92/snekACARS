"""
Data models for flight data and events.
"""
from dataclasses import dataclass, asdict
from typing import Optional
import json
import time


@dataclass
class FlightData:
    """
    Complete flight data captured from SimConnect.
    """
    timestamp: float
    latitude: float
    longitude: float
    altitude: float
    heading: float
    vertical_speed: float
    airspeed: float
    ground_speed: float
    on_ground: bool
    crashed: bool
    slew_active: bool
    paused: bool

    def get_server_subset(self) -> dict:
        """
        Return subset of data for server upload (position and movement only).
        """
        return {
            'timestamp': self.timestamp,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'altitude': self.altitude,
            'heading': self.heading,
            'vertical_speed': self.vertical_speed,
            'airspeed': self.airspeed,
            'ground_speed': self.ground_speed,
        }

    def to_json(self) -> str:
        """
        Convert to JSON string for local logging.
        """
        return json.dumps(asdict(self))

    @classmethod
    def from_simconnect(cls, sim_data: dict) -> 'FlightData':
        """
        Create FlightData from SimConnect response.
        """
        return cls(
            timestamp=time.time(),
            latitude=sim_data.get('PLANE_LATITUDE', 0.0),
            longitude=sim_data.get('PLANE_LONGITUDE', 0.0),
            altitude=sim_data.get('PLANE_ALTITUDE', 0.0),
            heading=sim_data.get('HEADING_INDICATOR', 0.0),
            vertical_speed=sim_data.get('VERTICAL_SPEED', 0.0),
            airspeed=sim_data.get('AIRSPEED_INDICATED', 0.0),
            ground_speed=sim_data.get('GROUND_VELOCITY', 0.0),
            on_ground=bool(sim_data.get('SIM_ON_GROUND', 0)),
            crashed=bool(sim_data.get('CRASH_FLAG', 0)),
            slew_active=bool(sim_data.get('IS_SLEW_ACTIVE', 0)),
            paused=sim_data.get('SIMULATION_RATE', 1.0) == 0.0,
        )


@dataclass
class FlightEvent:
    """
    Represents a detected flight event.
    """
    event_type: str  # "crash", "pause", "slew", "landing"
    timestamp: float
    details: Optional[dict] = None

    def to_json(self) -> str:
        """
        Convert to JSON string for logging.
        """
        return json.dumps(asdict(self))

    def __str__(self) -> str:
        """
        Human-readable string representation.
        """
        details_str = ""
        if self.details:
            if self.event_type == "landing" and "landing_rate" in self.details:
                details_str = f" (v/s: {self.details['landing_rate']:.0f} ft/min)"

        timestamp_str = time.strftime('%H:%M:%S', time.localtime(self.timestamp))
        return f"[{timestamp_str}] {self.event_type.upper()}{details_str}"
