"""
Rocket Configuration Module
===========================

This module provides configuration management for rocket parameters used in
the WindRider simulations. It includes the Calisto rocket configuration
based on RocketPy's example high-power rocket.

The RocketConfig class encapsulates all rocket-specific parameters including:
- Physical dimensions (radius, length, mass)
- Aerodynamic properties (drag coefficients, fin configuration)
- Motor specifications
- Center of gravity and center of pressure positions
- Parachute deployment parameters

Example:
    >>> from windrider.rocket_config import RocketConfig
    >>> config = RocketConfig.get_calisto_config()
    >>> print(f"Rocket mass: {config.mass} kg")
    >>> print(f"Static margin: {config.static_margin} calibers")
"""

import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


logger = logging.getLogger(__name__)


@dataclass
class RocketConfig:
    """
    Configuration class for rocket parameters.
    
    This class stores all necessary parameters to define a rocket in RocketPy,
    including physical dimensions, aerodynamic properties, motor specs, and
    recovery system configuration.
    
    Attributes:
        name: Rocket name/identifier
        radius: Rocket body radius in meters
        length: Total rocket length in meters
        mass: Dry mass (without motor) in kg
        inertia: Tuple of (I11, I22, I33) inertia tensor in kg*m^2
        center_of_mass: Distance from nosecone to center of mass in meters
        drag_coefficient: Overall drag coefficient
        
        motor_name: Motor designation (e.g., "Cesaroni_M1670")
        motor_dry_mass: Motor casing mass in kg
        motor_thrust_source: Path to thrust curve file or motor name
        motor_burn_time: Motor burn duration in seconds
        motor_position: Distance from nosecone to motor nozzle in meters
        
        nose_cone_length: Length of nose cone in meters
        nose_cone_kind: Shape type ("vonKarman", "conical", etc.)
        
        fin_count: Number of fins
        fin_root_chord: Fin root chord length in meters
        fin_tip_chord: Fin tip chord length in meters
        fin_span: Fin semi-span (height) in meters
        fin_position: Distance from nosecone to fin root leading edge in meters
        fin_cant_angle: Fin cant angle for roll stabilization in degrees
        
        rail_length: Length of launch rail in meters
        rail_buttons_position: Distance from nosecone to rail buttons in meters
        
        drogue_name: Drogue parachute identifier
        drogue_cd_s: Drogue parachute CdS (drag coefficient × area) in m^2
        drogue_trigger: Deployment trigger ("apogee", altitude, or time)
        drogue_sampling_rate: Sampling rate for drogue deployment in Hz
        drogue_lag: Deployment lag time in seconds
        
        main_name: Main parachute identifier
        main_cd_s: Main parachute CdS in m^2
        main_trigger: Deployment trigger (typically altitude in meters)
        main_sampling_rate: Sampling rate for main deployment in Hz
        main_lag: Deployment lag time in seconds
        
        static_margin: Static margin in calibers (auto-calculated if None)
    """
    
    # Basic properties
    name: str = "Calisto"
    radius: float = 0.0635  # 127mm diameter / 2
    length: float = 1.380
    mass: float = 14.426  # Dry mass without motor
    inertia: tuple = (6.321, 6.321, 0.034)  # (I11, I22, I33)
    center_of_mass: float = 0.0  # Will be calculated by RocketPy
    drag_coefficient: float = 0.5
    
    # Motor specifications
    motor_name: str = "Cesaroni_M1670"
    motor_dry_mass: float = 1.815
    motor_thrust_source: str = "Cesaroni_M1670"  # RocketPy built-in motor
    motor_burn_time: float = 3.9
    motor_position: float = -1.255  # From nosecone
    
    # Nose cone
    nose_cone_length: float = 0.55829
    nose_cone_kind: str = "vonKarman"
    nose_cone_position: float = 1.380
    
    # Fins
    fin_count: int = 4
    fin_root_chord: float = 0.120
    fin_tip_chord: float = 0.060
    fin_span: float = 0.110
    fin_position: float = -1.040  # From nosecone
    fin_cant_angle: float = 0.0
    fin_thickness: float = 0.003
    fin_airfoil: Optional[tuple] = None
    
    # Launch rail
    rail_length: float = 5.2
    rail_buttons_position: tuple = (-0.5, -0.7)  # Upper and lower buttons
    
    # Drogue parachute
    drogue_name: str = "Drogue"
    drogue_cd_s: float = 1.0  # CdS value
    drogue_trigger: str = "apogee"
    drogue_sampling_rate: int = 105
    drogue_lag: float = 1.5
    
    # Main parachute
    main_name: str = "Main"
    main_cd_s: float = 10.0
    main_trigger: float = 800.0  # Deploy at 800m altitude
    main_sampling_rate: int = 105
    main_lag: float = 1.5
    
    # Stability
    static_margin: Optional[float] = None  # Calculated automatically
    
    # Additional metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def get_calisto_config(cls) -> 'RocketConfig':
        """
        Get the default Calisto rocket configuration.
        
        This is a high-power rocket based on RocketPy's Calisto example,
        suitable for reaching approximately 3000m apogee under standard
        conditions.
        
        Returns:
            RocketConfig: Calisto rocket configuration object
            
        Example:
            >>> config = RocketConfig.get_calisto_config()
            >>> print(config.name)
            Calisto
        """
        config = cls()
        config.metadata = {
            "description": "High-power rocket for WindRider optimization",
            "target_apogee": 3000.0,
            "max_altitude": 4000.0,
            "expected_flight_time": 180.0,
            "launch_site": "Spaceport America, NM",
            "launch_site_coords": (32.990254, -106.974998, 1400.0),  # lat, lon, elevation
        }
        return config
    
    @classmethod
    def get_custom_config(
        cls,
        mass: float,
        radius: float,
        length: float,
        **kwargs
    ) -> 'RocketConfig':
        """
        Create a custom rocket configuration.
        
        Args:
            mass: Rocket dry mass in kg
            radius: Body radius in meters
            length: Total length in meters
            **kwargs: Additional configuration parameters
            
        Returns:
            RocketConfig: Custom rocket configuration
            
        Example:
            >>> config = RocketConfig.get_custom_config(
            ...     mass=15.0,
            ...     radius=0.075,
            ...     length=1.5,
            ...     fin_count=3
            ... )
        """
        config = cls(mass=mass, radius=radius, length=length, **kwargs)
        return config
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.
        
        Returns:
            Dictionary containing all configuration parameters
        """
        return {
            "name": self.name,
            "radius": self.radius,
            "length": self.length,
            "mass": self.mass,
            "inertia": self.inertia,
            "center_of_mass": self.center_of_mass,
            "drag_coefficient": self.drag_coefficient,
            "motor_name": self.motor_name,
            "motor_dry_mass": self.motor_dry_mass,
            "motor_thrust_source": self.motor_thrust_source,
            "motor_burn_time": self.motor_burn_time,
            "motor_position": self.motor_position,
            "nose_cone_length": self.nose_cone_length,
            "nose_cone_kind": self.nose_cone_kind,
            "fin_count": self.fin_count,
            "fin_root_chord": self.fin_root_chord,
            "fin_tip_chord": self.fin_tip_chord,
            "fin_span": self.fin_span,
            "fin_position": self.fin_position,
            "rail_length": self.rail_length,
            "drogue_cd_s": self.drogue_cd_s,
            "main_cd_s": self.main_cd_s,
            "main_trigger": self.main_trigger,
            "static_margin": self.static_margin,
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'RocketConfig':
        """
        Create configuration from dictionary.
        
        Args:
            config_dict: Dictionary containing configuration parameters
            
        Returns:
            RocketConfig: Configuration object
        """
        return cls(**config_dict)
    
    def validate(self) -> bool:
        """
        Validate configuration parameters.
        
        Checks that all parameters are within reasonable ranges and
        that the configuration is physically plausible.
        
        Returns:
            True if configuration is valid
            
        Raises:
            ValueError: If any parameter is invalid
        """
        if self.mass <= 0:
            raise ValueError(f"Mass must be positive, got {self.mass}")
        
        if self.radius <= 0:
            raise ValueError(f"Radius must be positive, got {self.radius}")
        
        if self.length <= 0:
            raise ValueError(f"Length must be positive, got {self.length}")
        
        if self.fin_count < 3:
            raise ValueError(f"Must have at least 3 fins, got {self.fin_count}")
        
        if self.drogue_cd_s <= 0:
            raise ValueError(f"Drogue CdS must be positive, got {self.drogue_cd_s}")
        
        if self.main_cd_s <= 0:
            raise ValueError(f"Main CdS must be positive, got {self.main_cd_s}")
        
        if self.rail_length <= 0:
            raise ValueError(f"Rail length must be positive, got {self.rail_length}")
        
        logger.info(f"Configuration '{self.name}' validated successfully")
        return True
    
    def calculate_static_margin(
        self,
        center_of_pressure: float,
        center_of_gravity: float
    ) -> float:
        """
        Calculate static margin in calibers.
        
        Static margin = (CP - CG) / (2 * radius)
        A stable rocket typically has a static margin > 1.5 calibers.
        
        Args:
            center_of_pressure: CP position from nosecone in meters
            center_of_gravity: CG position from nosecone in meters
            
        Returns:
            Static margin in calibers
            
        Example:
            >>> config = RocketConfig.get_calisto_config()
            >>> margin = config.calculate_static_margin(
            ...     center_of_pressure=-0.5,
            ...     center_of_gravity=-0.3
            ... )
            >>> print(f"Static margin: {margin:.2f} calibers")
        """
        diameter = 2 * self.radius
        static_margin = (center_of_pressure - center_of_gravity) / diameter
        self.static_margin = static_margin
        return static_margin
    
    def __str__(self) -> str:
        """String representation of configuration."""
        return (
            f"RocketConfig(name='{self.name}', "
            f"mass={self.mass}kg, "
            f"radius={self.radius}m, "
            f"length={self.length}m)"
        )
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return str(self.to_dict())