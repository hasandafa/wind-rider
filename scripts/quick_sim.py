#!/usr/bin/env python3
"""Quick simulation script."""

import argparse
import logging
from windrider import RocketEnv, RocketConfig
from windrider.utils import setup_logging


def main():
    """Run a quick simulation."""
    parser = argparse.ArgumentParser(description='Run quick simulation')
    parser.add_argument('--inclination', type=float, default=90.0,
                        help='Launch inclination (degrees)')
    parser.add_argument('--azimuth', type=float, default=0.0,
                        help='Launch azimuth (degrees)')
    args = parser.parse_args()
    
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("Running quick simulation")
    
    # Create environment and run
    env = RocketEnv(rocket_config=RocketConfig.get_calisto_config())
    obs, info = env.reset()
    
    action = [args.inclination, args.azimuth]
    obs, reward, done, truncated, info = env.step(action)
    
    print(f"\n=== Simulation Results ===")
    print(f"Apogee: {info.get('apogee', 0):.2f} m")
    print(f"Landing distance: {info.get('landing_distance', 0):.2f} m")
    print(f"Reward: {reward:.3f}")
    print(f"Success: {info.get('success', False)}")
    
    return 0


if __name__ == '__main__':
    exit(main())