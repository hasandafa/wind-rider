"""
Reward Calculation Module
=========================

This module implements various reward functions for the rocket launch
optimization environment. Different reward formulations can encourage
different behaviors in the RL agent.

Available reward types:
- Simple: Basic sparse reward based on success/failure
- Weighted: Multi-objective weighted sum
- Shaped: Dense reward with shaping for better learning

Example:
    >>> from windrider.rewards import RewardCalculator
    >>> calculator = RewardCalculator(
    ...     reward_type='weighted',
    ...     target_apogee=3000.0,
    ...     max_landing_distance=2500.0
    ... )
    >>> reward = calculator.calculate(
    ...     apogee=2950.0,
    ...     landing_distance=1800.0,
    ...     stable=True
    ... )
"""

import logging
import numpy as np
from typing import Dict, Any, Optional


logger = logging.getLogger(__name__)


class RewardCalculator:
    """
    Flexible reward calculator for rocket launch optimization.
    
    This class implements multiple reward formulations to guide RL agents
    toward successful rocket launches. The reward considers:
    - Apogee accuracy (how close to target altitude)
    - Landing precision (distance from launch site)
    - Flight stability
    - Bonus rewards for exceptional performance
    
    Attributes:
        reward_type: Type of reward function ('simple', 'weighted', 'shaped')
        target_apogee: Target altitude in meters
        max_landing_distance: Maximum acceptable landing distance in meters
        apogee_tolerance: Tolerance for apogee success criterion in meters
        weights: Dictionary of reward component weights
    """
    
    def __init__(
        self,
        reward_type: str = 'weighted',
        target_apogee: float = 3000.0,
        max_landing_distance: float = 2500.0,
        apogee_tolerance: float = 200.0,
        custom_weights: Optional[Dict[str, float]] = None
    ):
        """
        Initialize reward calculator.
        
        Args:
            reward_type: Reward function type
                - 'simple': Sparse binary reward
                - 'weighted': Weighted sum of objectives
                - 'shaped': Dense shaped reward for learning
            target_apogee: Target apogee altitude in meters
            max_landing_distance: Maximum acceptable landing distance in meters
            apogee_tolerance: Acceptable error margin for apogee in meters
            custom_weights: Custom weight dictionary (optional)
        """
        self.reward_type = reward_type
        self.target_apogee = target_apogee
        self.max_landing_distance = max_landing_distance
        self.apogee_tolerance = apogee_tolerance
        
        # Default weights for weighted and shaped rewards
        self.weights = {
            'apogee': 0.5,
            'landing': 0.4,
            'stability': 0.1,
            'bonus_success': 1.0,
            'penalty_failure': -1.0,
            'bonus_perfect': 2.0,
        }
        
        if custom_weights:
            self.weights.update(custom_weights)
        
        logger.info(
            f"RewardCalculator initialized with type='{reward_type}', "
            f"target_apogee={target_apogee}m, "
            f"max_landing_distance={max_landing_distance}m"
        )
    
    def calculate(
        self,
        apogee: float,
        landing_distance: float,
        stable: bool = True,
        flight_time: Optional[float] = None,
        impact_velocity: Optional[float] = None,
        info: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Calculate reward for a flight.
        
        Args:
            apogee: Achieved apogee altitude in meters
            landing_distance: Distance from launch site in meters
            stable: Whether flight was stable throughout
            flight_time: Total flight duration in seconds (optional)
            impact_velocity: Impact velocity in m/s (optional)
            info: Additional information dictionary (optional)
            
        Returns:
            Calculated reward value
            
        Example:
            >>> calculator = RewardCalculator()
            >>> reward = calculator.calculate(2950.0, 1800.0, True)
            >>> print(f"Reward: {reward:.3f}")
        """
        if self.reward_type == 'simple':
            return self._simple_reward(apogee, landing_distance, stable)
        elif self.reward_type == 'weighted':
            return self._weighted_reward(apogee, landing_distance, stable)
        elif self.reward_type == 'shaped':
            return self._shaped_reward(
                apogee, landing_distance, stable,
                flight_time, impact_velocity, info
            )
        else:
            logger.warning(f"Unknown reward type '{self.reward_type}', using weighted")
            return self._weighted_reward(apogee, landing_distance, stable)
    
    def _simple_reward(
        self,
        apogee: float,
        landing_distance: float,
        stable: bool
    ) -> float:
        """
        Simple sparse reward: +1 for success, -1 for failure.
        
        Success criteria:
        - Apogee within tolerance of target
        - Landing within max distance
        - Flight must be stable
        
        Args:
            apogee: Achieved apogee
            landing_distance: Landing distance
            stable: Stability flag
            
        Returns:
            +1.0 if success, -1.0 otherwise
        """
        apogee_error = abs(apogee - self.target_apogee)
        
        if not stable:
            return -1.0
        
        if apogee_error <= self.apogee_tolerance and landing_distance <= self.max_landing_distance:
            return 1.0
        else:
            return -1.0
    
    def _weighted_reward(
        self,
        apogee: float,
        landing_distance: float,
        stable: bool
    ) -> float:
        """
        Weighted multi-objective reward.
        
        Combines normalized apogee error and landing distance error
        with configurable weights. Adds bonus for meeting both objectives.
        
        Args:
            apogee: Achieved apogee
            landing_distance: Landing distance
            stable: Stability flag
            
        Returns:
            Weighted reward value
        """
        # Calculate errors
        apogee_error = abs(apogee - self.target_apogee)
        
        # Normalize errors to [0, 1] range
        # Better performance = higher score
        apogee_score = max(0.0, 1.0 - (apogee_error / self.target_apogee))
        landing_score = max(0.0, 1.0 - (landing_distance / self.max_landing_distance))
        
        # Stability component
        stability_score = 1.0 if stable else 0.0
        
        # Weighted sum
        reward = (
            self.weights['apogee'] * apogee_score +
            self.weights['landing'] * landing_score +
            self.weights['stability'] * stability_score
        )
        
        # Success bonus: both objectives met
        if apogee_error <= self.apogee_tolerance and landing_distance <= self.max_landing_distance and stable:
            reward += self.weights['bonus_success']
            
            # Perfect landing bonus
            if apogee_error <= 50.0 and landing_distance <= 500.0:
                reward += self.weights['bonus_perfect']
        
        # Failure penalty: unstable or way off target
        if not stable or apogee_error > self.target_apogee * 0.5:
            reward += self.weights['penalty_failure']
        
        return reward
    
    def _shaped_reward(
        self,
        apogee: float,
        landing_distance: float,
        stable: bool,
        flight_time: Optional[float] = None,
        impact_velocity: Optional[float] = None,
        info: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Dense shaped reward for improved learning.
        
        Provides more granular feedback using:
        - Exponential decay for errors (smoother gradient)
        - Flight time consideration
        - Impact velocity penalty
        - Progressive bonuses
        
        Args:
            apogee: Achieved apogee
            landing_distance: Landing distance
            stable: Stability flag
            flight_time: Flight duration
            impact_velocity: Impact velocity
            info: Additional info
            
        Returns:
            Shaped reward value
        """
        # Calculate errors
        apogee_error = abs(apogee - self.target_apogee)
        
        # Exponential decay for smoother gradients
        # exp(-k * error) gives values close to 1 for small errors, approaching 0 for large errors
        apogee_score = np.exp(-apogee_error / 500.0)  # 500m characteristic length
        landing_score = np.exp(-landing_distance / 1000.0)  # 1000m characteristic length
        
        # Stability component with smooth transition
        stability_score = 1.0 if stable else -0.5
        
        # Base reward from objectives
        reward = (
            self.weights['apogee'] * apogee_score +
            self.weights['landing'] * landing_score +
            self.weights['stability'] * stability_score
        )
        
        # Flight time bonus (prefer reasonable flight times)
        if flight_time is not None:
            # Ideal flight time around 180 seconds
            flight_time_score = np.exp(-abs(flight_time - 180.0) / 60.0)
            reward += 0.1 * flight_time_score
        
        # Impact velocity penalty (prefer soft landings)
        if impact_velocity is not None:
            # Penalize hard impacts (> 10 m/s)
            if impact_velocity > 10.0:
                velocity_penalty = -0.2 * (impact_velocity - 10.0) / 10.0
                reward += max(velocity_penalty, -0.5)  # Cap penalty
        
        # Progressive success bonuses
        if stable:
            # Level 1: Decent attempt
            if apogee_error <= self.target_apogee * 0.2:
                reward += 0.5
            
            # Level 2: Good performance
            if apogee_error <= self.apogee_tolerance and landing_distance <= self.max_landing_distance:
                reward += 1.0
            
            # Level 3: Excellent performance
            if apogee_error <= 100.0 and landing_distance <= 1000.0:
                reward += 1.5
            
            # Level 4: Perfect execution
            if apogee_error <= 50.0 and landing_distance <= 500.0:
                reward += 2.0
        
        # Severe failure penalty
        if not stable or apogee < self.target_apogee * 0.3:
            reward -= 2.0
        
        return reward
    
    def is_success(
        self,
        apogee: float,
        landing_distance: float,
        stable: bool
    ) -> bool:
        """
        Determine if flight meets success criteria.
        
        Args:
            apogee: Achieved apogee
            landing_distance: Landing distance
            stable: Stability flag
            
        Returns:
            True if flight is successful
        """
        apogee_error = abs(apogee - self.target_apogee)
        return (
            stable and
            apogee_error <= self.apogee_tolerance and
            landing_distance <= self.max_landing_distance
        )
    
    def get_reward_info(
        self,
        apogee: float,
        landing_distance: float,
        stable: bool
    ) -> Dict[str, Any]:
        """
        Get detailed breakdown of reward components.
        
        Args:
            apogee: Achieved apogee
            landing_distance: Landing distance
            stable: Stability flag
            
        Returns:
            Dictionary with reward component breakdown
        """
        apogee_error = abs(apogee - self.target_apogee)
        apogee_score = max(0.0, 1.0 - (apogee_error / self.target_apogee))
        landing_score = max(0.0, 1.0 - (landing_distance / self.max_landing_distance))
        
        return {
            'apogee_error': apogee_error,
            'apogee_score': apogee_score,
            'landing_score': landing_score,
            'stable': stable,
            'success': self.is_success(apogee, landing_distance, stable),
            'total_reward': self.calculate(apogee, landing_distance, stable),
        }
    
    def update_weights(self, new_weights: Dict[str, float]) -> None:
        """
        Update reward weights dynamically.
        
        Args:
            new_weights: Dictionary of new weight values
        """
        self.weights.update(new_weights)
        logger.info(f"Reward weights updated: {self.weights}")
    
    def __str__(self) -> str:
        """String representation."""
        return (
            f"RewardCalculator(type='{self.reward_type}', "
            f"target_apogee={self.target_apogee}m, "
            f"max_distance={self.max_landing_distance}m)"
        )