"""
Display evaluation results and model performance metrics.

This script reads evaluation results from JSON files and displays
comprehensive statistics including success rate, average metrics,
and detailed episode information.

Usage:
    python scripts/results.py
    python scripts/results.py --file results/evaluation.json
    python scripts/results.py --compare results/run1.json results/run2.json
"""

import json
import argparse
from pathlib import Path
from typing import Dict, List, Any
import numpy as np


def load_results(filepath: str) -> List[Dict[str, Any]]:
    """Load evaluation results from JSON file."""
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Handle different JSON formats
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and 'episodes' in data:
            return data['episodes']
        else:
            print(f"⚠️  Warning: Unexpected JSON format in {filepath}")
            return []
    
    except FileNotFoundError:
        print(f"❌ File not found: {filepath}")
        return []
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON file: {filepath}")
        return []


def calculate_statistics(episodes: List[Dict[str, Any]]) -> Dict[str, float]:
    """Calculate statistics from episode data."""
    if not episodes:
        return {}
    
    rewards = [e.get('reward', 0) for e in episodes if 'reward' in e]
    apogees = [e.get('apogee', 0) for e in episodes]
    landings = [e.get('landing_distance', 0) for e in episodes]
    flight_times = [e.get('flight_time', 0) for e in episodes]
    successes = [e.get('success', False) for e in episodes]
    
    # Calculate statistics
    stats = {
        'total_episodes': len(episodes),
        'success_count': sum(successes),
        'success_rate': sum(successes) / len(successes) if successes else 0,
        
        # Reward stats
        'mean_reward': np.mean(rewards) if rewards else 0,
        'std_reward': np.std(rewards) if rewards else 0,
        'min_reward': np.min(rewards) if rewards else 0,
        'max_reward': np.max(rewards) if rewards else 0,
        
        # Apogee stats
        'mean_apogee': np.mean(apogees) if apogees else 0,
        'std_apogee': np.std(apogees) if apogees else 0,
        'min_apogee': np.min(apogees) if apogees else 0,
        'max_apogee': np.max(apogees) if apogees else 0,
        'target_apogee': 3000,  # Default target
        'apogee_error': np.mean([abs(a - 3000) for a in apogees]) if apogees else 0,
        
        # Landing stats
        'mean_landing': np.mean(landings) if landings else 0,
        'std_landing': np.std(landings) if landings else 0,
        'min_landing': np.min(landings) if landings else 0,
        'max_landing': np.max(landings) if landings else 0,
        
        # Flight time stats
        'mean_flight_time': np.mean(flight_times) if flight_times else 0,
        'std_flight_time': np.std(flight_times) if flight_times else 0,
    }
    
    return stats


def display_episode_results(episodes: List[Dict[str, Any]], show_all: bool = False):
    """Display individual episode results."""
    print("=" * 80)
    print("EPISODE RESULTS")
    print("=" * 80)
    print()
    
    # Display header
    print(f"{'Ep':>3} {'Status':^7} {'Reward':>8} {'Apogee':>9} {'Landing':>9} "
          f"{'Flight':>8} {'Incl':>6} {'Azim':>6}")
    print("-" * 80)
    
    # Display episodes
    display_count = len(episodes) if show_all else min(10, len(episodes))
    
    for i, episode in enumerate(episodes[:display_count], 1):
        status = "✅ PASS" if episode.get('success', False) else "❌ FAIL"
        reward = episode.get('reward', 0)
        apogee = episode.get('apogee', 0)
        landing = episode.get('landing_distance', 0)
        flight_time = episode.get('flight_time', 0)
        inclination = episode.get('inclination', 0)
        azimuth = episode.get('azimuth', 0)
        
        print(f"{i:3d} {status:^7} {reward:8.3f} {apogee:8.1f}m {landing:8.1f}m "
              f"{flight_time:7.1f}s {inclination:5.1f}° {azimuth:5.1f}°")
    
    if len(episodes) > display_count:
        print(f"\n... and {len(episodes) - display_count} more episodes")
        print("(Use --show-all flag to display all episodes)")
    
    print()


def display_statistics(stats: Dict[str, float]):
    """Display statistical summary."""
    print("=" * 80)
    print("STATISTICAL SUMMARY")
    print("=" * 80)
    print()
    
    # Success metrics
    print("🎯 SUCCESS METRICS")
    print("-" * 80)
    print(f"Total Episodes:        {stats['total_episodes']:>6d}")
    print(f"Successful Launches:   {stats['success_count']:>6d}")
    print(f"Success Rate:          {stats['success_rate']:>6.1%}")
    print()
    
    # Reward metrics
    print("💰 REWARD METRICS")
    print("-" * 80)
    print(f"Average Reward:        {stats['mean_reward']:>10.4f} ± {stats['std_reward']:.4f}")
    print(f"Best Reward:           {stats['max_reward']:>10.4f}")
    print(f"Worst Reward:          {stats['min_reward']:>10.4f}")
    print()
    
    # Apogee metrics
    print("🚀 APOGEE METRICS")
    print("-" * 80)
    print(f"Target Apogee:         {stats['target_apogee']:>10.1f} m")
    print(f"Average Apogee:        {stats['mean_apogee']:>10.1f} m ± {stats['std_apogee']:.1f} m")
    print(f"Average Error:         {stats['apogee_error']:>10.1f} m")
    print(f"Min Apogee:            {stats['min_apogee']:>10.1f} m")
    print(f"Max Apogee:            {stats['max_apogee']:>10.1f} m")
    print()
    
    # Landing metrics
    print("🎯 LANDING METRICS")
    print("-" * 80)
    print(f"Average Landing Dist:  {stats['mean_landing']:>10.1f} m ± {stats['std_landing']:.1f} m")
    print(f"Best Landing:          {stats['min_landing']:>10.1f} m")
    print(f"Worst Landing:         {stats['max_landing']:>10.1f} m")
    print()
    
    # Flight time metrics
    print("⏱️  FLIGHT TIME METRICS")
    print("-" * 80)
    print(f"Average Flight Time:   {stats['mean_flight_time']:>10.1f} s ± {stats['std_flight_time']:.1f} s")
    print()


def display_comparison(files: List[str]):
    """Display comparison between multiple result files."""
    print("=" * 80)
    print("MODEL COMPARISON")
    print("=" * 80)
    print()
    
    all_stats = []
    file_names = []
    
    for filepath in files:
        episodes = load_results(filepath)
        if episodes:
            stats = calculate_statistics(episodes)
            all_stats.append(stats)
            file_names.append(Path(filepath).stem)
    
    if not all_stats:
        print("❌ No valid results to compare")
        return
    
    # Display comparison table
    print(f"{'Metric':<25} " + " ".join([f"{name:>15}" for name in file_names]))
    print("-" * (25 + 16 * len(file_names)))
    
    metrics = [
        ('Success Rate', 'success_rate', '{:.1%}'),
        ('Avg Reward', 'mean_reward', '{:.4f}'),
        ('Avg Apogee (m)', 'mean_apogee', '{:.1f}'),
        ('Apogee Error (m)', 'apogee_error', '{:.1f}'),
        ('Avg Landing (m)', 'mean_landing', '{:.1f}'),
        ('Avg Flight Time (s)', 'mean_flight_time', '{:.1f}'),
    ]
    
    for label, key, fmt in metrics:
        values = [fmt.format(stats.get(key, 0)) for stats in all_stats]
        print(f"{label:<25} " + " ".join([f"{v:>15}" for v in values]))
    
    print()


def display_insights(stats: Dict[str, float]):
    """Display performance insights and recommendations."""
    print("=" * 80)
    print("💡 PERFORMANCE INSIGHTS")
    print("=" * 80)
    print()
    
    # Success rate analysis
    if stats['success_rate'] >= 0.7:
        print("✅ Excellent success rate! Model is performing well.")
    elif stats['success_rate'] >= 0.4:
        print("⚠️  Moderate success rate. Consider more training.")
    elif stats['success_rate'] >= 0.1:
        print("⚠️  Low success rate. Model needs more training.")
    else:
        print("❌ Very low success rate. Model needs significant training.")
    
    print()
    
    # Apogee analysis
    apogee_error_pct = (stats['apogee_error'] / stats['target_apogee']) * 100
    if apogee_error_pct < 5:
        print(f"✅ Apogee accuracy excellent: {apogee_error_pct:.1f}% error")
    elif apogee_error_pct < 15:
        print(f"⚠️  Apogee accuracy moderate: {apogee_error_pct:.1f}% error")
    else:
        print(f"❌ Apogee accuracy poor: {apogee_error_pct:.1f}% error")
    
    print()
    
    # Landing analysis
    if stats['mean_landing'] < 500:
        print("✅ Landing precision excellent!")
    elif stats['mean_landing'] < 1500:
        print("⚠️  Landing precision moderate")
    else:
        print("❌ Landing precision needs improvement")
    
    print()
    
    # Recommendations
    print("📋 RECOMMENDATIONS:")
    print()
    
    if stats['success_rate'] < 0.5:
        print("  1. Train for more timesteps (10k-50k)")
        print("  2. Adjust hyperparameters (learning rate, exploration)")
    
    if apogee_error_pct > 20:
        print("  3. Consider using a different motor")
        print("  4. Adjust target apogee to match rocket capability")
    
    if stats['mean_landing'] > 1500:
        print("  5. Improve azimuth control for better landing precision")
        print("  6. Train with more diverse wind conditions")
    
    print()


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description='Display evaluation results and model performance'
    )
    parser.add_argument(
        '--file', '-f',
        type=str,
        default='results/evaluation.json',
        help='Path to evaluation results JSON file'
    )
    parser.add_argument(
        '--compare', '-c',
        nargs='+',
        help='Compare multiple result files'
    )
    parser.add_argument(
        '--show-all',
        action='store_true',
        help='Show all episodes (not just first 10)'
    )
    parser.add_argument(
        '--no-insights',
        action='store_true',
        help='Skip performance insights'
    )
    
    args = parser.parse_args()
    
    print()
    print("=" * 80)
    print("WINDRIDER EVALUATION RESULTS")
    print("=" * 80)
    print()
    
    # Comparison mode
    if args.compare:
        display_comparison(args.compare)
        return
    
    # Single file mode
    episodes = load_results(args.file)
    
    if not episodes:
        print("❌ No results to display")
        return
    
    # Calculate statistics
    stats = calculate_statistics(episodes)
    
    # Display results
    display_episode_results(episodes, show_all=args.show_all)
    display_statistics(stats)
    
    if not args.no_insights:
        display_insights(stats)
    
    print("=" * 80)
    print()


if __name__ == "__main__":
    main()