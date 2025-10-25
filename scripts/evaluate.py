#!/usr/bin/env python3
"""Evaluation script for trained agents."""

import argparse
import logging
from stable_baselines3 import PPO, SAC # pyright: ignore[reportMissingImports]
from windrider import RocketEnv, RocketConfig
from windrider.utils import setup_logging, save_results
from agents.train_agent import evaluate_agent


def main():
    """Main evaluation function."""
    parser = argparse.ArgumentParser(description='Evaluate trained agent')
    parser.add_argument('--model-path', type=str, required=True,
                        help='Path to trained model')
    parser.add_argument('--n-episodes', type=int, default=100,
                        help='Number of evaluation episodes')
    parser.add_argument('--algorithm', type=str, default='PPO',
                        choices=['PPO', 'SAC'])
    args = parser.parse_args()
    
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info(f"Evaluating model: {args.model_path}")
    
    # Load model
    if args.algorithm == 'PPO':
        model = PPO.load(args.model_path)
    else:
        model = SAC.load(args.model_path)
    
    # Create environment
    env = RocketEnv(rocket_config=RocketConfig.get_calisto_config())
    
    # Evaluate
    results = evaluate_agent(model, env, args.n_episodes)
    
    # Save results
    save_results(results, 'results/', 'evaluation')
    
    logger.info("Evaluation complete!")
    
    return 0


if __name__ == '__main__':
    exit(main())