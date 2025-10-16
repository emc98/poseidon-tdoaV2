# least_square.py
import numpy as np
from scipy.optimize import least_squares
from target import Target 
import random 
import math 

sound_speed = 1500  # Speed of sound in water (m/s)

# Global counter for simple movement simulation
_TICK = 0 

def time_difference_model(params, microphones):
    """Calculates predicted time differences based on a position guess (params)."""
    x, y = params
    dists = np.array([np.hypot(x - mic[0], y - mic[1]) for mic in microphones])
    times = dists / sound_speed
    return times - times[0]

def objective(params, microphones, observed_differences):
    """The function to minimize: the difference between predicted and observed TDOAs."""
    predicted_diffs = time_difference_model(params, microphones)
    return predicted_diffs[1:] - np.array(observed_differences)

def estimate_position(microphones, true_position, depth_sensor_reading) -> Target:
    """Estimate (x,y,z) based on TDOA and depth sensor reading."""
    # 1. Calculate the 'true' observed time differences 
    dists = np.array([np.hypot(true_position[0] - mic[0], true_position[1] - mic[1]) 
                      for mic in microphones])
    times = dists / sound_speed
    observed_differences = list(times[1:] - times[0])

    # 2. Run the Least Squares Solver
    initial_guess = [1.0, 1.0]
    result = least_squares(objective, x0=initial_guess,
                           args=(microphones, observed_differences))
    x, y = map(float, result.x)
    
    # 3. CRITICAL FIX: Ensure depth (Z) is NEGATIVE for visualization
    z = -abs(float(depth_sensor_reading))
    
    # 4. Calculate metrics
    # Calculate position error (distance from estimated to true position)
    error_m = np.hypot(x - true_position[0], y - true_position[1])
    
    # Calculate TDOA residual RMS
    predicted_diffs = time_difference_model([x, y], microphones)
    residuals = predicted_diffs[1:] - np.array(observed_differences)
    tdoa_residual_rms = float(np.sqrt(np.mean(residuals**2)))
    
    n_sensors = len(microphones)

    return Target(x, y, z, error_m=error_m, n_sensors=n_sensors, 
                  tdoa_residual_rms=tdoa_residual_rms, note="") 

def get_dummy_position() -> Target:
    """
    Generates dummy data that simulates a source near the center (0, 0) 
    with movement and depth.
    """
    global _TICK
    _TICK += 1
    
    microphones = [(0, 0), (5, 0), (0, 5)] 

    # Position closer to center, with slight circular movement
    base_x = 1.5 + math.sin(_TICK * 0.2) * 0.7 
    base_y = 1.5 + math.cos(_TICK * 0.2) * 0.7
    true_position = (base_x, base_y) 

    # Depth sensor reading (3m +/- 1m)
    depth_magnitude = 3.0 + random.uniform(-1.0, 1.0) 
    
    return estimate_position(microphones, true_position, depth_magnitude)