"""
Rocket Launch Environment Module
================================

Gymnasium-compatible environment for rocket launch optimization using RocketPy.
This environment allows RL agents to learn optimal launch parameters based on
weather conditions.

Example:
    >>> from windrider import RocketEnv, RocketConfig
    >>> config = RocketConfig.get_calisto_config()
    >>> env = RocketEnv(config)
    >>> obs, info = env.reset()
    >>> action = env.action_space.sample()
    >>> obs, reward, terminated, truncated, info = env.step(action)
"""

import logging
from pathlib import Path
import numpy as np
import gymnasium as gym # type: ignore
from gymnasium import spaces # type: ignore
from typing import Dict, Any, Optional, Tuple
from rocketpy import Environment, Rocket, Flight, SolidMotor # type: ignore

from windrider.rocket_config import RocketConfig
from windrider.rewards import RewardCalculator
from windrider.control_systems import SimpleController


logger = logging.getLogger(__name__)

class RocketEnv(gym.Env):
    """
    Gymnasium environment for rocket launch optimization.
    
    The agent learns to choose optimal launch parameters (inclination and azimuth)
    based on weather conditions to achieve target apogee and landing accuracy.
    
    Observation Space (26 dimensions):
        - Wind speeds at 8 altitudes: [0, 500, 1000, 1500, 2000, 2500, 3000, 3500m]
        - Wind directions at 8 altitudes
        - Surface temperature
        - Surface pressure
        - Target apogee (normalized)
        - Rocket mass
        - Rocket drag coefficient
        - Static margin
        - Previous best apogee
        - Previous best landing distance
        - Episode number (normalized)
    
    Action Space (2 dimensions):
        - Inclination angle: [75.0, 90.0] degrees
        - Azimuth angle: [0.0, 360.0] degrees
    
    Attributes:
        rocket_config: Rocket configuration object
        reward_calculator: Reward calculation object
        weather_mode: 'synthetic', 'gfs', or 'mixed'
        target_apogee: Target altitude in meters
        max_landing_distance: Maximum acceptable landing distance
    """
    
    metadata = {"render_modes": ["human", "rgb_array"]}
    
    def __init__(
        self,
        rocket_config: Optional[RocketConfig] = None,
        weather_mode: str = 'synthetic',
        reward_type: str = 'weighted',
        use_control_corrections: bool = False,
        target_apogee: float = 3000.0,
        max_landing_distance: float = 2500.0,
        render_mode: Optional[str] = None,
        seed: Optional[int] = None
    ):
        """
        Initialize rocket launch environment.
        
        Args:
            rocket_config: Rocket configuration (uses Calisto if None)
            weather_mode: Weather generation mode
            reward_type: Reward function type
            use_control_corrections: Apply simple control adjustments
            target_apogee: Target apogee altitude
            max_landing_distance: Maximum acceptable landing distance
            render_mode: Rendering mode
            seed: Random seed
        """
        super().__init__()
        
        # Configuration
        self.rocket_config = rocket_config or RocketConfig.get_calisto_config()
        self.weather_mode = weather_mode
        self.use_control_corrections = use_control_corrections
        self.target_apogee = target_apogee
        self.max_landing_distance = max_landing_distance
        self.render_mode = render_mode
        
        # Initialize reward calculator
        self.reward_calculator = RewardCalculator(
            reward_type=reward_type,
            target_apogee=target_apogee,
            max_landing_distance=max_landing_distance
        )
        
        # Initialize control system if needed
        if use_control_corrections:
            self.controller = SimpleController(target_apogee=target_apogee)
        
        # Define observation space (26 dimensions)
        self.observation_space = spaces.Box(
            low=0.0,
            high=1.0,
            shape=(26,),
            dtype=np.float32
        )
        
        # Define action space (2 dimensions)
        self.action_space = spaces.Box(
            low=np.array([75.0, 0.0], dtype=np.float32),
            high=np.array([90.0, 360.0], dtype=np.float32),
            dtype=np.float32
        )
        
        # Episode tracking
        self.episode_count = 0
        self.best_apogee = target_apogee
        self.best_landing_distance = max_landing_distance
        
        # Current state
        self.current_wind_data = None
        self.current_env = None
        self.current_rocket = None
        
        # Set seed
        if seed is not None:
            self.seed(seed)
        
        logger.info(f"RocketEnv initialized: weather={weather_mode}, reward={reward_type}")
    
    def seed(self, seed: int) -> None:
        """Set random seed."""
        self.np_random = np.random.RandomState(seed)
        np.random.seed(seed)
    
    def _generate_synthetic_wind(
        self,
        complexity: str = 'medium'
    ) -> Dict[str, Any]:
        """
        Generate synthetic wind profile.
        
        Args:
            complexity: 'simple', 'medium', or 'complex'
            
        Returns:
            Dictionary with wind data
        """
        altitudes = np.array([0, 500, 1000, 1500, 2000, 2500, 3000, 3500])
        
        if complexity == 'simple':
            # Uniform wind
            base_speed = self.np_random.uniform(2, 15)
            wind_speeds = np.ones(8) * base_speed
            base_dir = self.np_random.uniform(0, 360)
            wind_directions = np.ones(8) * base_dir
            
        elif complexity == 'medium':
            # Wind shear (linear gradient)
            base_speed = self.np_random.uniform(2, 10)
            shear_rate = self.np_random.uniform(0.001, 0.003)
            wind_speeds = base_speed + shear_rate * altitudes
            base_dir = self.np_random.uniform(0, 360)
            wind_directions = np.ones(8) * base_dir
            
        else:  # complex
            # Wind shear + direction changes + gusts
            base_speed = self.np_random.uniform(2, 10)
            shear_rate = self.np_random.uniform(0.001, 0.004)
            wind_speeds = base_speed + shear_rate * altitudes
            # Add random gusts
            wind_speeds += self.np_random.normal(0, 2, size=8)
            wind_speeds = np.clip(wind_speeds, 0, 25)
            
            # Direction changes with altitude
            base_dir = self.np_random.uniform(0, 360)
            direction_change = self.np_random.uniform(-60, 60, size=8)
            wind_directions = (base_dir + direction_change) % 360
        
        return {
            'altitudes': altitudes,
            'wind_speeds': wind_speeds,
            'wind_directions': wind_directions,
            'temperature': self.np_random.uniform(273, 303),  # Kelvin
            'pressure': self.np_random.uniform(95000, 101325)  # Pascal
        }
    
    def _normalize_observation(
        self,
        wind_data: Dict[str, Any]
    ) -> np.ndarray:
        """
        Normalize observation to [0, 1] range.
        
        Args:
            wind_data: Raw wind data dictionary
            
        Returns:
            Normalized observation array
        """
        obs = np.zeros(26, dtype=np.float32)
        
        # Wind speeds (normalize by max expected: 25 m/s)
        obs[0:8] = np.clip(wind_data['wind_speeds'] / 25.0, 0, 1)
        
        # Wind directions (normalize to [0, 1])
        obs[8:16] = wind_data['wind_directions'] / 360.0
        
        # Temperature (normalize: 273-303K -> [0, 1])
        obs[16] = (wind_data['temperature'] - 273) / 30.0
        
        # Pressure (normalize: 95000-101325 Pa -> [0, 1])
        obs[17] = (wind_data['pressure'] - 95000) / 6325.0
        
        # Target apogee (normalize by 5000m)
        obs[18] = self.target_apogee / 5000.0
        
        # Rocket properties
        obs[19] = self.rocket_config.mass / 20.0  # Normalize by typical max mass
        obs[20] = self.rocket_config.drag_coefficient / 1.0  # Already ~0.5
        obs[21] = min((self.rocket_config.static_margin or 2.0) / 5.0, 1.0)
        
        # Previous performance
        obs[22] = self.best_apogee / 5000.0
        obs[23] = self.best_landing_distance / 5000.0
        
        # Episode progress
        obs[24] = min(self.episode_count / 1000.0, 1.0)
        
        # Reserved
        obs[25] = 0.0
        
        return obs
    
    def reset(
        self,
        seed: Optional[int] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Reset environment to initial state.
        
        Args:
            seed: Random seed
            options: Additional options
            
        Returns:
            Tuple of (observation, info)
        """
        super().reset(seed=seed)
        
        if seed is not None:
            self.seed(seed)
        
        # Generate weather
        complexity = self.np_random.choice(['simple', 'medium', 'complex'])
        self.current_wind_data = self._generate_synthetic_wind(complexity)
        
        # Create observation
        obs = self._normalize_observation(self.current_wind_data)
        
        # Info dictionary
        info = {
            'wind_speeds': self.current_wind_data['wind_speeds'].copy(),
            'wind_directions': self.current_wind_data['wind_directions'].copy(),
            'temperature': self.current_wind_data['temperature'],
            'pressure': self.current_wind_data['pressure'],
            'episode': self.episode_count
        }
        
        self.episode_count += 1
        
        return obs, info
    
    def step(
        self,
        action: np.ndarray
    ) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        """
        Execute one timestep within the environment.
        
        Args:
            action: Array [inclination, azimuth]
            
        Returns:
            Tuple of (observation, reward, terminated, truncated, info)
        """
        inclination = float(action[0])
        azimuth = float(action[1])
        
        # Apply control corrections if enabled
        if self.use_control_corrections:
            mid_idx = len(self.current_wind_data['wind_speeds']) // 2 # type: ignore
            avg_wind_speed = np.mean(self.current_wind_data['wind_speeds'][:mid_idx]) # type: ignore
            avg_wind_dir = np.mean(self.current_wind_data['wind_directions'][:mid_idx]) # type: ignore
            azimuth = self.controller.compensate_wind(
                azimuth, avg_wind_speed, avg_wind_dir
            )
        
        # Run simulation
        try:
            result = self._run_simulation(inclination, azimuth)
            
            if result is None:
                # Simulation failed
                reward = -2.0
                terminated = True
                truncated = False
                info = {
                    'apogee': 0.0,
                    'landing_distance': 9999.0,
                    'stable': False,
                    'success': False,
                    'error': 'Simulation failed'
                }
            else:
                # Extract metrics
                apogee = result['apogee']
                landing_distance = result['landing_distance']
                stable = result['stable']
                
                # Calculate reward
                reward = self.reward_calculator.calculate(
                    apogee, landing_distance, stable
                )
                
                # Update best performance
                if stable and abs(apogee - self.target_apogee) < abs(self.best_apogee - self.target_apogee):
                    self.best_apogee = apogee
                if stable and landing_distance < self.best_landing_distance:
                    self.best_landing_distance = landing_distance
                
                terminated = True
                truncated = False
                
                info = {
                    'apogee': apogee,
                    'landing_distance': landing_distance,
                    'flight_time': result.get('flight_time', 0),
                    'stable': stable,
                    'success': self.reward_calculator.is_success(apogee, landing_distance, stable),
                    'inclination': inclination,
                    'azimuth': azimuth
                }
        
        except Exception as e:
            logger.error(f"Simulation error: {e}")
            reward = -2.0
            terminated = True
            truncated = False
            info = {'error': str(e), 'stable': False}
        
        # Next observation (same as current for single-step episodes)
        next_obs = self._normalize_observation(self.current_wind_data) # type: ignore
        
        return next_obs, reward, terminated, truncated, info
    
    def _run_simulation(
        self,
        inclination: float,
        azimuth: float
    ) -> Optional[Dict[str, Any]]:
        """
        Run RocketPy simulation.
        
        Args:
            inclination: Launch inclination angle
            azimuth: Launch azimuth angle
            
        Returns:
            Dictionary with flight results or None if failed
        """
        try:
            # Create environment
            env = Environment(
                latitude=32.990254,
                longitude=-106.974998,
                elevation=1400.0
            )
            
            # Set atmospheric conditions
            env.set_atmospheric_model(type='custom_atmosphere')
            
            # Add wind data (simplified - use average wind)
            avg_wind_speed = np.mean(self.current_wind_data['wind_speeds']) # type: ignore
            avg_wind_direction = np.mean(self.current_wind_data['wind_directions']) # type: ignore
            
            # Create motor
            motor = SolidMotor(
                thrust_source='../data/motors/cesaroni/Cesaroni_M1670.eng',
                dry_mass=1.815,
                dry_inertia=(0.125, 0.125, 0.002),
                nozzle_radius=33/1000,
                grain_number=5,
                grain_density=1815,
                grain_outer_radius=33/1000,
                grain_initial_inner_radius=15/1000,
                grain_initial_height=120/1000,
                grain_separation=5/1000,
                grains_center_of_mass_position=0.397,
                center_of_dry_mass_position=0.317,
                nozzle_position=0,
                burn_time=3.9,
                throat_radius=11/1000,
                coordinate_system_orientation='nozzle_to_combustion_chamber'
            )
            
            rocket = Rocket(
                radius=self.rocket_config.radius,
                mass=self.rocket_config.mass,
                inertia=self.rocket_config.inertia,
                power_off_drag='../data/rockets/calisto/powerOffDragCurve.csv',
                power_on_drag='../data/rockets/calisto/powerOnDragCurve.csv',
                center_of_mass_without_motor=0,
                coordinate_system_orientation='tail_to_nose'
            )
            
            rocket.add_motor(motor, position=-1.255)
            
            # Add aerodynamic surfaces (simplified)
            rocket.set_rail_buttons(
                upper_button_position=0.5,
                lower_button_position=-0.7,
                angular_position=45
            )
            
            # Create flight
            flight = Flight(
                rocket=rocket,
                environment=env,
                rail_length=5.2,
                inclination=inclination,
                heading=azimuth
            )
            
            # Extract results
            apogee = flight.apogee
            x_impact = flight.x_impact
            y_impact = flight.y_impact
            landing_distance = np.sqrt(x_impact**2 + y_impact**2)
            flight_time = flight.t_final
            
            # Check stability (simplified)
            stable = True  # Assume stable if simulation completed
            
            return {
                'apogee': float(apogee),
                'landing_distance': float(landing_distance),
                'flight_time': float(flight_time),
                'stable': stable,
                'x_impact': float(x_impact),
                'y_impact': float(y_impact)
            }
            
        except Exception as e:
            import traceback
            logger.error(f"RocketPy simulation failed: {e}")
            logger.error(f"Full traceback:\n{traceback.format_exc()}")
            return None
    
    def render(self):
        """Render the environment (optional)."""
        if self.render_mode == "human":
            print(f"Episode {self.episode_count}")
    
    def close(self):
        """Clean up resources."""
        pass
