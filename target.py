# target.py
from datetime import datetime
from typing import Tuple

class Target:
    """
    Represents a single, timestamped position estimate (x, y, z) 
    from the TDOA solver.
    """
    
    def __init__(self, x: float, y: float, z: float, error_m: float = 0.0, 
                 n_sensors: int = 0, tdoa_residual_rms: float = 0.0, note: str = ""):
        """
        Initializes the Target object with Cartesian coordinates 
        and the current timestamp.
        
        :param x: Estimated x-coordinate (m)
        :param y: Estimated y-coordinate (m)
        :param z: Estimated z-coordinate (depth, m). Must be negative for underwater use.
        :param error_m: Position estimation error in meters
        :param n_sensors: Number of sensors used in calculation
        :param tdoa_residual_rms: RMS of TDOA residuals
        :param note: Optional note/comment
        """
        self.x = x
        self.y = y
        self.z = z
        self.error_m = error_m
        self.n_sensors = n_sensors
        self.tdoa_residual_rms = tdoa_residual_rms
        self.note = note
        self.timestamp = datetime.now()
        
    def get_position_tuple(self) -> Tuple[float, float, float]:
        """
        Returns the position as a simple (x, y, z) tuple, 
        making the object's data iterable for unpacking in main_window.py.
        """
        return (self.x, self.y, self.z)
        
    def __str__(self) -> str:
        """
        Custom string representation for logging/terminal output.
        """
        ts_str = self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        return (f"{ts_str} -> x: {self.x:.2f}, y: {self.y:.2f}, depth: {self.z:.2f}")