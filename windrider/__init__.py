"""
WindRider: RL-based Rocket Launch Optimization
==============================================

WindRider is a reinforcement learning toolkit for optimizing rocket launch
parameters based on weather conditions. It combines RocketPy simulations with
Gymnasium environments and Stable-Baselines3 agents to teach rockets to launch
smarter in windy conditions.

Key Features:
- Gymnasium-compatible environment for rocket launch optimization
- Integration with RocketPy for high-fidelity physics simulations
- Support for real weather forecasts (GFS/NAM/RAP)
- Simple control system implementations for baseline comparison
- Comprehensive visualization tools including Google Earth export
- Practical stability analysis tools

Main Components:
- RocketEnv: Gymnasium environment for RL training
- RocketConfig: Configuration management for rocket parameters
- RewardCalculator: Flexible reward function implementations
- SimpleController: Baseline control algorithms
- StabilityChecker: Practical stability verification
- Visualizer: Plotting and visualization utilities

Example:
    >>> from windrider import RocketEnv, RocketConfig
    >>> config = RocketConfig.get_calisto_config()
    >>> env = RocketEnv(config)
    >>> obs, info = env.reset()
    >>> action = env.action_space.sample()
    >>> obs, reward, terminated, truncated, info = env.step(action)

Author: Abdullah Hasan Dafa
License: MIT
Repository: https://github.com/hasandafa/wind-rider
"""

from windrider.environment import RocketEnv
from windrider.rocket_config import RocketConfig
from windrider.rewards import RewardCalculator
from windrider.control_systems import SimpleController, PIDController
from windrider.stability import StabilityChecker
from windrider.visualization import Visualizer
from windrider.utils import (
    normalize_angle,
    calculate_distance,
    load_config,
    save_results,
)

__all__ = [
    "RocketEnv",
    "RocketConfig",
    "RewardCalculator",
    "SimpleController",
    "PIDController",
    "StabilityChecker",
    "Visualizer",
    "normalize_angle",
    "calculate_distance",
    "load_config",
    "save_results",
]

__version__ = "dev"
__author__ = "Abdullah Hasan Dafa"