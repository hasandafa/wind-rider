"""
Utility Functions Module
========================

This module provides utility functions used throughout the WindRider package,
including angle normalization, distance calculations, configuration loading,
and results saving.

Example:
    >>> from windrider.utils import normalize_angle, calculate_distance
    >>> angle = normalize_angle(370.0)  # Returns 10.0
    >>> distance = calculate_distance(0, 0, 100, 100)
"""

import logging
import yaml
import json
import pickle
import numpy as np
from pathlib import Path
from typing import Dict, Any, Union, List, Tuple, Optional
from datetime import datetime


logger = logging.getLogger(__name__)


def normalize_angle(angle: float, min_val: float = 0.0, max_val: float = 360.0) -> float:
    """
    Normalize angle to specified range.
    
    Args:
        angle: Angle in degrees
        min_val: Minimum value of range
        max_val: Maximum value of range
        
    Returns:
        Normalized angle within [min_val, max_val)
        
    Example:
        >>> normalize_angle(370.0)
        10.0
        >>> normalize_angle(-10.0)
        350.0
    """
    range_size = max_val - min_val
    return ((angle - min_val) % range_size) + min_val


def calculate_distance(
    x1: float,
    y1: float,
    x2: float,
    y2: float
) -> float:
    """
    Calculate Euclidean distance between two points.
    
    Args:
        x1, y1: Coordinates of first point
        x2, y2: Coordinates of second point
        
    Returns:
        Distance in same units as inputs
        
    Example:
        >>> calculate_distance(0, 0, 3, 4)
        5.0
    """
    return np.sqrt((x2 - x1)**2 + (y2 - y1)**2)


def haversine_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> float:
    """
    Calculate great-circle distance between two points on Earth.
    
    Uses the Haversine formula to compute distance in meters.
    
    Args:
        lat1, lon1: Latitude and longitude of first point in degrees
        lat2, lon2: Latitude and longitude of second point in degrees
        
    Returns:
        Distance in meters
        
    Example:
        >>> # Distance from NYC to LA
        >>> distance = haversine_distance(40.7128, -74.0060, 34.0522, -118.2437)
        >>> print(f"{distance / 1000:.0f} km")
    """
    R = 6371000  # Earth radius in meters
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))
    
    return R * c


def load_config(config_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to YAML configuration file
        
    Returns:
        Configuration dictionary
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        yaml.YAMLError: If YAML parsing fails
        
    Example:
        >>> config = load_config('configs/default_config.yaml')
        >>> print(config['target_apogee'])
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Loaded configuration from {config_path}")
        return config
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML config: {e}")
        raise


def save_config(config: Dict[str, Any], save_path: Union[str, Path]) -> None:
    """
    Save configuration to YAML file.
    
    Args:
        config: Configuration dictionary
        save_path: Path to save YAML file
        
    Example:
        >>> config = {'target_apogee': 3000, 'max_landing_distance': 2500}
        >>> save_config(config, 'my_config.yaml')
    """
    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(save_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    logger.info(f"Saved configuration to {save_path}")


def save_results(
    results: Dict[str, Any],
    save_dir: Union[str, Path],
    filename: str = None,
    formats: List[str] = ['json', 'pickle']
) -> List[Path]:
    """
    Save results in multiple formats.
    
    Args:
        results: Results dictionary to save
        save_dir: Directory to save results
        filename: Base filename (without extension)
        formats: List of formats ('json', 'pickle', 'yaml')
        
    Returns:
        List of paths where results were saved
        
    Example:
        >>> results = {'apogee': 2950.0, 'landing_distance': 1800.0}
        >>> paths = save_results(results, 'results/', 'experiment_1')
    """
    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'results_{timestamp}'
    
    saved_paths = []
    
    if 'json' in formats:
        json_path = save_dir / f'{filename}.json'
        with open(json_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        saved_paths.append(json_path)
        logger.info(f"Saved JSON results to {json_path}")
    
    if 'pickle' in formats:
        pickle_path = save_dir / f'{filename}.pkl'
        with open(pickle_path, 'wb') as f:
            pickle.dump(results, f)
        saved_paths.append(pickle_path)
        logger.info(f"Saved pickle results to {pickle_path}")
    
    if 'yaml' in formats:
        yaml_path = save_dir / f'{filename}.yaml'
        with open(yaml_path, 'w') as f:
            yaml.dump(results, f, default_flow_style=False)
        saved_paths.append(yaml_path)
        logger.info(f"Saved YAML results to {yaml_path}")
    
    return saved_paths


def load_results(results_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Load results from file (auto-detect format).
    
    Args:
        results_path: Path to results file
        
    Returns:
        Results dictionary
        
    Example:
        >>> results = load_results('results/experiment_1.json')
    """
    results_path = Path(results_path)
    
    if not results_path.exists():
        raise FileNotFoundError(f"Results file not found: {results_path}")
    
    suffix = results_path.suffix.lower()
    
    if suffix == '.json':
        with open(results_path, 'r') as f:
            results = json.load(f)
    elif suffix == '.pkl':
        with open(results_path, 'rb') as f:
            results = pickle.load(f)
    elif suffix in ['.yaml', '.yml']:
        with open(results_path, 'r') as f:
            results = yaml.safe_load(f)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")
    
    logger.info(f"Loaded results from {results_path}")
    return results


def moving_average(data: np.ndarray, window_size: int) -> np.ndarray:
    """
    Calculate moving average of data.
    
    Args:
        data: Input data array
        window_size: Size of moving window
        
    Returns:
        Moving average array (same length as input)
        
    Example:
        >>> data = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        >>> smoothed = moving_average(data, window_size=3)
    """
    if window_size < 1:
        return data
    
    if len(data) < window_size:
        window_size = len(data)
    
    # Use convolution for efficient moving average
    cumsum = np.cumsum(np.insert(data, 0, 0))
    moving_avg = (cumsum[window_size:] - cumsum[:-window_size]) / window_size
    
    # Pad to match input length
    pad_size = len(data) - len(moving_avg)
    if pad_size > 0:
        moving_avg = np.concatenate([data[:pad_size], moving_avg])
    
    return moving_avg


def create_results_summary(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Create summary statistics from list of results.
    
    Args:
        results_list: List of result dictionaries
        
    Returns:
        Summary dictionary with mean, std, min, max, etc.
        
    Example:
        >>> results = [
        ...     {'apogee': 2950, 'landing_distance': 1800},
        ...     {'apogee': 3050, 'landing_distance': 2100}
        ... ]
        >>> summary = create_results_summary(results)
    """
    if not results_list:
        return {}
    
    # Extract all numeric keys
    numeric_keys = set()
    for result in results_list:
        for key, value in result.items():
            if isinstance(value, (int, float, np.number)):
                numeric_keys.add(key)
    
    summary = {}
    for key in numeric_keys:
        values = [r[key] for r in results_list if key in r]
        if values:
            summary[key] = {
                'mean': float(np.mean(values)),
                'std': float(np.std(values)),
                'min': float(np.min(values)),
                'max': float(np.max(values)),
                'median': float(np.median(values)),
                'count': len(values),
            }
    
    return summary


def setup_logging(
    log_file: Optional[Union[str, Path]] = None,
    level: int = logging.INFO,
    format_string: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
) -> None:
    """
    Setup logging configuration.
    
    Args:
        log_file: Path to log file (optional)
        level: Logging level
        format_string: Log message format
        
    Example:
        >>> setup_logging('logs/training.log', level=logging.DEBUG)
    """
    handlers = [logging.StreamHandler()]
    
    if log_file:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=level,
        format=format_string,
        handlers=handlers
    )
    
    logger.info("Logging setup complete")


def ensure_dir(directory: Union[str, Path]) -> Path:
    """
    Ensure directory exists, create if it doesn't.
    
    Args:
        directory: Directory path
        
    Returns:
        Path object for the directory
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def get_timestamp() -> str:
    """
    Get current timestamp string.
    
    Returns:
        Timestamp in format: YYYYMMDD_HHMMSS
        
    Example:
        >>> timestamp = get_timestamp()
        >>> print(timestamp)  # e.g., '20250124_153045'
    """
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def linear_schedule(initial_value: float, final_value: float) -> callable:
    """
    Create linear learning rate schedule for SB3.
    
    Args:
        initial_value: Initial value
        final_value: Final value at progress = 1.0
        
    Returns:
        Schedule function that takes progress and returns value
        
    Example:
        >>> schedule = linear_schedule(0.001, 0.0001)
        >>> lr = schedule(0.5)  # Returns 0.00055 (halfway)
    """
    def schedule_func(progress_remaining: float) -> float:
        """
        Progress will decrease from 1 (beginning) to 0 (end of training).
        
        Args:
            progress_remaining: Remaining progress (1.0 -> 0.0)
            
        Returns:
            Current value
        """
        return final_value + progress_remaining * (initial_value - final_value)
    
    return schedule_func