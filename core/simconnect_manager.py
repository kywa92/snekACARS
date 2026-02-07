"""
SimConnect manager for interfacing with Microsoft Flight Simulator.
"""
from typing import Optional
from SimConnect import SimConnect, AircraftRequests
from core.data_models import FlightData
import config


class SimConnectManager:
    """
    Manages connection to MSFS via SimConnect and data retrieval.
    """

    def __init__(self):
        self.sm: Optional[SimConnect] = None
        self.aq: Optional[AircraftRequests] = None
        self.is_connected = False

    def connect(self) -> tuple[bool, Optional[str]]:
        """
        Establish connection to SimConnect.

        Returns:
            Tuple of (success, error_message)
        """
        try:
            # Create SimConnect instance
            self.sm = SimConnect()
            self.aq = AircraftRequests(self.sm, _time=0)

            # Test connection by requesting a simple variable
            test_value = self.aq.get("PLANE_LATITUDE")

            self.is_connected = True
            return True, None

        except Exception as e:
            self.is_connected = False
            self.sm = None
            self.aq = None
            return False, f"Failed to connect to SimConnect: {str(e)}"

    def disconnect(self):
        """
        Close SimConnect connection.
        """
        if self.sm:
            try:
                self.sm.exit()
            except:
                pass
            finally:
                self.sm = None
                self.aq = None
                self.is_connected = False

    def get_flight_data(self) -> Optional[FlightData]:
        """
        Request all flight variables from SimConnect and create FlightData object.

        Returns:
            FlightData object or None if connection failed
        """
        if not self.is_connected or not self.aq:
            return None

        try:
            # Request all variables
            sim_data = {}

            for var in config.SIMCONNECT_VARS:
                try:
                    value = self.aq.get(var)
                    sim_data[var] = value
                except Exception as e:
                    # If a specific variable fails, log it but continue
                    print(f"Warning: Failed to get {var}: {e}")
                    sim_data[var] = 0

            # Create FlightData object
            flight_data = FlightData.from_simconnect(sim_data)
            return flight_data

        except Exception as e:
            # Connection might have been lost
            print(f"Error getting flight data: {e}")
            self.is_connected = False
            return None

    def reconnect(self) -> tuple[bool, Optional[str]]:
        """
        Attempt to reconnect to SimConnect.

        Returns:
            Tuple of (success, error_message)
        """
        self.disconnect()
        return self.connect()
