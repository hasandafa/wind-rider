"""Training agent module for WindRider."""

import logging
from stable_baselines3 import PPO, SAC
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize
from stable_baselines3.common.callbacks import CheckpointCallback, EvalCallback
from typing import Optional, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


def train_agent(
    env,
    algorithm: str = 'PPO',
    total_timesteps: int = 100000,
    save_path: str = 'models/agent',
    tensorboard_log: str = 'tensorboard_logs/',
    **kwargs
) -> Any:
    """
    Train RL agent.
    
    Args:
        env: Gymnasium environment
        algorithm: 'PPO' or 'SAC'
        total_timesteps: Number of training steps
        save_path: Path to save model
        tensorboard_log: Tensorboard log directory
        **kwargs: Additional algorithm parameters
        
    Returns:
        Trained model
    """
    # Vectorize environment
    vec_env = DummyVecEnv([lambda: env])
    vec_env = VecNormalize(vec_env, norm_obs=True, norm_reward=True)
    
    # Create callbacks
    checkpoint_callback = CheckpointCallback(
        save_freq=10000,
        save_path=Path(save_path).parent,
        name_prefix='checkpoint'
    )
    
    # Initialize model
    if algorithm == 'PPO':
        model = PPO(
            'MlpPolicy',
            vec_env,
            verbose=1,
            tensorboard_log=tensorboard_log,
            **kwargs
        )
    elif algorithm == 'SAC':
        model = SAC(
            'MlpPolicy',
            vec_env,
            verbose=1,
            tensorboard_log=tensorboard_log,
            **kwargs
        )
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    
    logger.info(f"Training {algorithm} for {total_timesteps} timesteps")
    
    # Train
    model.learn(
        total_timesteps=total_timesteps,
        callback=checkpoint_callback,
        progress_bar=True
    )
    
    # Save final model
    model.save(save_path)
    vec_env.save(f"{save_path}_vecnormalize.pkl")
    
    logger.info(f"Model saved to {save_path}")
    
    return model


def evaluate_agent(model, env, n_episodes: int = 100) -> Dict[str, Any]:
    """
    Evaluate trained agent.
    
    Args:
        model: Trained model
        env: Evaluation environment
        n_episodes: Number of evaluation episodes
        
    Returns:
        Dictionary with evaluation results
    """
    results = []
    
    for episode in range(n_episodes):
        obs, info = env.reset()
        done = False
        
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
        
        results.append(info)
    
    return results