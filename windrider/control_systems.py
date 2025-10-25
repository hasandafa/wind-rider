"""
Simple Control Systems Module
=============================

Implements basic control algorithms for rocket launch optimization.
Provides baseline comparison methods including simple wind compensation
and PID controllers (educational purposes only - not used in main system).

Example:
    >>> from windrider.control_systems import SimpleController
    >>> controller = SimpleController()
    >>> corrected_angle = controller.compensate_wind(
    ...     azimuth=0.0,
    ...     wind_speed=10.0,
    ...     wind_direction=90.0
    ... )
"""

import logging
import numpy as np
from typing import Dict, Any, Optional, Tuple


logger = logging.getLogger(__name__)


class SimpleController:
    """
    Simple wind compensation controller.
    
    Implements basic ballistic wind drift compensation without complex
    control theory. Provides baseline performance for comparison with RL.
    
    Attributes:
        compensation_factor: How aggressively to compensate for wind (0-1)
        target_apogee: Target altitude for trajectory calculation
    """
    
    def __init__(
        self,
        compensation_factor: float = 0.7,
        target_apogee: float = 3000.0
    ):
        """
        Initialize simple controller.
        
        Args:
            compensation_factor: Wind compensation strength (0-1)
            target_apogee: Target apogee altitude in meters
        """
        self.compensation_factor = compensation_factor
        self.target_apogee = target_apogee
        logger.info(f"SimpleController initialized with factor={compensation_factor}")
    
    def compensate_wind(
        self,
        azimuth: float,
        wind_speed: float,
        wind_direction: float,
        estimated_flight_time: float = 60.0
    ) -> float:
        """
        Calculate azimuth correction for wind compensation.
        
        Simple heuristic: aim slightly upwind to compensate for drift.
        
        Args:
            azimuth: Desired azimuth without wind (degrees)
            wind_speed: Wind speed at altitude (m/s)
            wind_direction: Wind from direction (degrees)
            estimated_flight_time: Estimated ascent time (seconds)
            
        Returns:
            Corrected azimuth angle (degrees)
        """
        # Calculate expected drift
        drift_distance = wind_speed * estimated_flight_time * self.compensation_factor
        
        # Estimate compensation angle
        # Rough approximation based on drift distance and target altitude
        compensation_angle = np.arctan2(drift_distance, self.target_apogee) * 180.0 / np.pi
        
        # Apply compensation opposite to wind direction
        corrected_azimuth = azimuth - compensation_angle * np.sign(np.sin(np.radians(wind_direction - azimuth)))
        
        # Normalize to [0, 360)
        corrected_azimuth = corrected_azimuth % 360.0
        
        logger.debug(f"Wind compensation: {azimuth:.1f}° -> {corrected_azimuth:.1f}°")
        return corrected_azimuth
    
    def suggest_launch_parameters(
        self,
        wind_speeds: np.ndarray,
        wind_directions: np.ndarray,
        altitudes: np.ndarray
    ) -> Dict[str, float]:
        """
        Suggest launch parameters based on wind profile.
        
        Args:
            wind_speeds: Wind speeds at different altitudes (m/s)
            wind_directions: Wind directions at altitudes (degrees)
            altitudes: Altitude points (meters)
            
        Returns:
            Dictionary with suggested inclination and azimuth
        """
        # Use wind at mid-altitude for compensation
        mid_idx = len(wind_speeds) // 2
        avg_wind_speed = np.mean(wind_speeds[:mid_idx])
        avg_wind_direction = np.mean(wind_directions[:mid_idx])
        
        # Start with vertical launch
        inclination = 90.0
        azimuth = 0.0
        
        # Apply wind compensation
        corrected_azimuth = self.compensate_wind(
            azimuth, avg_wind_speed, avg_wind_direction
        )
        
        return {
            'inclination': inclination,
            'azimuth': corrected_azimuth,
            'wind_speed': float(avg_wind_speed),
            'wind_direction': float(avg_wind_direction)
        }


class PIDController:
    """
    Simple PID controller (educational demonstration only).
    
    This is included for educational purposes to show basic control concepts.
    NOT used in the main WindRider system - we keep it simple!
    
    Attributes:
        kp: Proportional gain
        ki: Integral gain
        kd: Derivative gain
    """
    
    def __init__(self, kp: float = 1.0, ki: float = 0.0, kd: float = 0.0):
        """
        Initialize PID controller.
        
        Args:
            kp: Proportional gain
            ki: Integral gain
            kd: Derivative gain
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd
        
        self.integral = 0.0
        self.previous_error = 0.0
        
        logger.info(f"PID controller initialized: Kp={kp}, Ki={ki}, Kd={kd}")
    
    def update(
        self,
        error: float,
        dt: float = 0.1
    ) -> float:
        """
        Calculate PID control output.
        
        Args:
            error: Current error (setpoint - measurement)
            dt: Time step in seconds
            
        Returns:
            Control output
        """
        # Proportional term
        p_term = self.kp * error
        
        # Integral term
        self.integral += error * dt
        i_term = self.ki * self.integral
        
        # Derivative term
        derivative = (error - self.previous_error) / dt if dt > 0 else 0.0
        d_term = self.kd * derivative
        
        # Save for next iteration
        self.previous_error = error
        
        # Total output
        output = p_term + i_term + d_term
        
        return output
    
    def reset(self):
        """Reset PID controller state."""
        self.integral = 0.0
        self.previous_error = 0.0