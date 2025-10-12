# target.py
from datetime import datetime
from typing import Tuple

class Target:
    """
    Represents a single, timestamped position estimate (x, y, z) 
    from the TDOA solver.
    """
    
    def __init__(self, x: float, y: float, z: float):
        """
        Initializes the Target object with Cartesian coordinates 
        and the current timestamp.
        
        :param x: Estimated x-coordinate (m)
        :param y: Estimated y-coordinate (m)
        :param z: Estimated z-coordinate (depth, m). Must be negative for underwater use.
        """
        self.x = x
        self.y = y
        self.z = z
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