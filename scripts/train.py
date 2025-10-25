#!/usr/bin/env python3
"""Training script for WindRider RL agent."""

import argparse
import logging
from pathlib import Path
from windrider import RocketEnv, RocketConfig
from windrider.utils import setup_logging, load_config, ensure_dir
from agents.train_agent import train_agent


def main():
    """Main training function."""
    parser = argparse.ArgumentParser(description='Train WindRider RL agent')
    parser.add_argument('--config', type=str, default='scripts/configs/training_config.yaml',
                        help='Path to training config file')
    parser.add_argument('--timesteps', type=int, default=100000,
                        help='Total training timesteps')
    parser.add_argument('--save-dir', type=str, default='models/',
                        help='Directory to save models')
    parser.add_argument('--algorithm', type=str, default='PPO',
                        choices=['PPO', 'SAC'], help='RL algorithm')
    args = parser.parse_args()
    
    # Setup logging
    ensure_dir('logs')
    setup_logging('logs/training.log')
    logger = logging.getLogger(__name__)
    
    logger.info("Starting WindRider training")
    
    # Create environment
    rocket_config = RocketConfig.get_calisto_config()
    env = RocketEnv(
        rocket_config=rocket_config,
        weather_mode='synthetic',
        reward_type='weighted'
    )
    
    # Train agent
    ensure_dir(args.save_dir)
    model = train_agent(
        env,
        algorithm=args.algorithm,
        total_timesteps=args.timesteps,
        n_steps=128,
        batch_size=64,
        save_path=Path(args.save_dir) / 'trained_agent'
    )
    
    logger.info("Training complete!")
    
    return 0


if __name__ == '__main__':
    exit(main())