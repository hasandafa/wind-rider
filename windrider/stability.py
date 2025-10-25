"""
Stability Checking Module
=========================

This module provides practical stability verification tools for rocket
configurations and flight trajectories. Uses empirical checks rather than
complex theoretical analysis.

Example:
    >>> from windrider.stability import StabilityChecker
    >>> checker = StabilityChecker()
    >>> is_stable = checker.check_static_margin(center_of_pressure=-0.5,
    ...                                          center_of_gravity=-0.3,
    ...                                          diameter=0.127)
"""

import logging
import numpy as np
from typing import Dict, Any, Optional, Tuple


logger = logging.getLogger(__name__)


class StabilityChecker:
    """
    Practical stability verification for rockets.
    
    Performs empirical checks on rocket stability including:
    - Static margin verification
    - Launch angle safety checks
    - Flight trajectory stability assessment
    
    Attributes:
        min_static_margin: Minimum acceptable static margin in calibers
        max_tilt_angle: Maximum safe launch tilt from vertical in degrees
    """
    
    def __init__(
        self,
        min_static_margin: float = 1.5,
        max_tilt_angle: float = 15.0
    ):
        """
        Initialize stability checker.
        
        Args:
            min_static_margin: Minimum static margin in calibers
            max_tilt_angle: Maximum safe tilt angle in degrees
        """
        self.min_static_margin = min_static_margin
        self.max_tilt_angle = max_tilt_angle
        logger.info(f"StabilityChecker initialized with min_margin={min_static_margin}, max_tilt={max_tilt_angle}")
    
    def check_static_margin(
        self,
        center_of_pressure: float,
        center_of_gravity: float,
        diameter: float
    ) -> bool:
        """
        Check if static margin is sufficient.
        
        Static margin = (CP - CG) / diameter
        Stable rockets typically have margin > 1.5 calibers.
        
        Args:
            center_of_pressure: CP position from nosecone (meters)
            center_of_gravity: CG position from nosecone (meters)
            diameter: Rocket diameter (meters)
            
        Returns:
            True if static margin is acceptable
        """
        static_margin = (center_of_pressure - center_of_gravity) / diameter
        is_stable = static_margin >= self.min_static_margin
        
        logger.debug(f"Static margin: {static_margin:.2f} calibers, stable: {is_stable}")
        return is_stable
    
    def check_launch_angle(self, inclination: float) -> bool:
        """
        Check if launch angle is within safe bounds.
        
        Args:
            inclination: Launch inclination angle (90 = vertical)
            
        Returns:
            True if angle is safe
        """
        tilt_from_vertical = abs(90.0 - inclination)
        is_safe = tilt_from_vertical <= self.max_tilt_angle
        
        logger.debug(f"Launch tilt: {tilt_from_vertical:.2f}°, safe: {is_safe}")
        return is_safe
    
    def analyze_flight_stability(
        self,
        attitude_angles: np.ndarray,
        time_steps: np.ndarray
    ) -> Dict[str, Any]:
        """
        Analyze flight trajectory stability.
        
        Args:
            attitude_angles: Array of attitude angles over time
            time_steps: Corresponding time points
            
        Returns:
            Dictionary with stability metrics
        """
        # Check for excessive oscillations
        angle_std = np.std(attitude_angles)
        max_deviation = np.max(np.abs(attitude_angles))
        
        # Check for divergence (increasing oscillations)
        mid_point = len(attitude_angles) // 2
        first_half_std = np.std(attitude_angles[:mid_point])
        second_half_std = np.std(attitude_angles[mid_point:])
        is_diverging = second_half_std > first_half_std * 1.5
        
        # Overall stability assessment
        is_stable = angle_std < 10.0 and max_deviation < 30.0 and not is_diverging
        
        return {
            'is_stable': is_stable,
            'angle_std': float(angle_std),
            'max_deviation': float(max_deviation),
            'is_diverging': is_diverging,
            'stability_score': float(1.0 / (1.0 + angle_std/10.0))
        }