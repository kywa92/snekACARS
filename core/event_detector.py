"""
Event detector for identifying flight events from data changes.
"""
from typing import Optional, List
from core.data_models import FlightData, FlightEvent
import time


class EventDetector:
    """
    Detects flight events by tracking state transitions.
    """

    def __init__(self):
        self.previous_data: Optional[FlightData] = None

    def process_flight_data(self, current_data: FlightData) -> List[FlightEvent]:
        """
        Process new flight data and detect events.

        Args:
            current_data: Current FlightData

        Returns:
            List of detected FlightEvent objects
        """
        events = []

        if self.previous_data is not None:
            # Detect crash
            crash_event = self._detect_crash(self.previous_data, current_data)
            if crash_event:
                events.append(crash_event)

            # Detect pause
            pause_event = self._detect_pause(self.previous_data, current_data)
            if pause_event:
                events.append(pause_event)

            # Detect slew
            slew_event = self._detect_slew(self.previous_data, current_data)
            if slew_event:
                events.append(slew_event)

            # Detect landing
            landing_event = self._detect_landing(self.previous_data, current_data)
            if landing_event:
                events.append(landing_event)

        # Update previous data
        self.previous_data = current_data

        return events

    def _detect_crash(self, prev: FlightData, curr: FlightData) -> Optional[FlightEvent]:
        """
        Detect crash: CRASH_FLAG changes from false to true.
        """
        if not prev.crashed and curr.crashed:
            return FlightEvent(
                event_type="crash",
                timestamp=curr.timestamp,
                details={}
            )
        return None

    def _detect_pause(self, prev: FlightData, curr: FlightData) -> Optional[FlightEvent]:
        """
        Detect pause: SIMULATION_RATE becomes 0.
        """
        if not prev.paused and curr.paused:
            return FlightEvent(
                event_type="pause",
                timestamp=curr.timestamp,
                details={}
            )
        return None

    def _detect_slew(self, prev: FlightData, curr: FlightData) -> Optional[FlightEvent]:
        """
        Detect slew: IS_SLEW_ACTIVE becomes true.
        """
        if not prev.slew_active and curr.slew_active:
            return FlightEvent(
                event_type="slew",
                timestamp=curr.timestamp,
                details={}
            )
        return None

    def _detect_landing(self, prev: FlightData, curr: FlightData) -> Optional[FlightEvent]:
        """
        Detect landing: SIM_ON_GROUND transitions from false to true.
        Capture vertical speed at moment of touchdown.
        """
        if not prev.on_ground and curr.on_ground:
            return FlightEvent(
                event_type="landing",
                timestamp=curr.timestamp,
                details={
                    "landing_rate": curr.vertical_speed
                }
            )
        return None

    def reset(self):
        """
        Reset detector state.
        """
        self.previous_data = None
