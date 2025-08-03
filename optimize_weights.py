#!/usr/bin/env python3
"""
Bayesian Optimization for Yut AI Strategy Weights
==================================================

This script uses Bayesian optimization to find optimal weights for the 
bot_final_v0.py strategy, maximizing win rate against the baseline.
"""

import sys
import numpy as np
import time
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

import yut.engine
import example_player
from bot_final_v0 import ExamplePlayer as OptimizedBot

try:
    from skopt import gp_minimize
    from skopt.space import Real
    from skopt.utils import use_named_args
    SKOPT_AVAILABLE = True
except ImportError:
    print("⚠️ scikit-optimize not available. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'scikit-optimize'])
    from skopt import gp_minimize
    from skopt.space import Real
    from skopt.utils import use_named_args
    SKOPT_AVAILABLE = True

# Define the search space for weights based on original bot_final_v0.py analysis
# Original implicit values: capture_bonus=1, finishing_bonus=1, winning_bonus=1000, 
# shortcut_bonus=0, early_game_modifier=1, distance_weight=1, danger_weight=1, throw_again_bonus=1

search_space = [
    Real(0.5, 2.0, name='distance_weight'),           # Original: 1.0, range ±100%
    Real(0.0, 2.0, name='danger_weight'),             # Original: 1.0, range 0-200%
    Real(0.5, 3.0, name='throw_again_bonus'),         # Original: 1.0, range 50%-300%
    Real(0.5, 3.0, name='capture_bonus'),             # Original: 1.0, range 50%-300%
    Real(0.5, 3.0, name='finishing_bonus'),           # Original: 1.0, range 50%-300%
    Real(500.0, 1500.0, name='winning_bonus'),        # Original: 1000, range ±50%
    Real(0.5, 2.0, name='early_game_modifier'),       # Original: 1.0, range ±100%
    Real(-0.5, 1.0, name='shortcut_bonus')            # Original: 0.0, range small around 0
]

def evaluate_weights(weights_dict, num_games=50, quiet=True):
    """
    Evaluate a set of weights by playing games against baseline.
    
    Args:
        weights_dict: Dictionary of weight values
        num_games: Number of games to play for evaluation
        quiet: Whether to suppress output
        
    Returns:
        Win rate (0.0 to 1.0)
    """
    optimized_player = OptimizedBot(weights_dict)
    baseline_player = example_player.ExamplePlayer()
    engine = yut.engine.GameEngine()
    
    wins = 0
    total_games = num_games * 2  # Play as both player 1 and 2
    
    # Play as player 1
    for seed in range(num_games):
        winner = engine.play(optimized_player, baseline_player, seed=seed + 10000)
        if winner == 0:
            wins += 1
    
    # Play as player 2
    for seed in range(num_games):
        winner = engine.play(baseline_player, optimized_player, seed=seed + 20000)
        if winner == 1:
            wins += 1
    
    win_rate = wins / total_games
    
    if not quiet:
        print(f"Win rate: {win_rate:.3f} ({wins}/{total_games})")
    
    return win_rate

@use_named_args(search_space)
def objective(**weights):
    """
    Objective function for Bayesian optimization.
    Returns negative win rate (since gp_minimize minimizes).
    """
    win_rate = evaluate_weights(weights, num_games=40, quiet=True)  # Increased games for stability
    
    # Print progress
    print(f"Weights: {weights}")
    print(f"Win rate: {win_rate:.3f}")
    print("-" * 50)
    
    return -win_rate  # Negative because gp_minimize minimizes

def run_optimization(n_calls=40, n_initial_points=12):
    """
    Run Bayesian optimization to find optimal weights.
    
    Args:
        n_calls: Total number of evaluations (reduced for focused search)
        n_initial_points: Number of random initial points (increased proportion)
    """
    print("🎯 BAYESIAN OPTIMIZATION FOR YUT AI WEIGHTS")
    print("=" * 60)
    print(f"Search space: {len(search_space)} parameters (focused ranges)")
    print(f"Total evaluations: {n_calls}")
    print(f"Initial random points: {n_initial_points}")
    print("=" * 60)
    
    # Test baseline performance with more games for accuracy
    baseline_weights = {
        'distance_weight': 1.0,
        'danger_weight': 1.0,
        'throw_again_bonus': 1.0,
        'capture_bonus': 1.0,
        'finishing_bonus': 1.0,
        'winning_bonus': 1000.0,
        'early_game_modifier': 1.0,
        'shortcut_bonus': 0.0
    }
    
    print("📊 Testing baseline weights...")
    baseline_performance = evaluate_weights(baseline_weights, num_games=75, quiet=False)
    print(f"Baseline performance: {baseline_performance:.3f}")
    print("-" * 60)
    
    # Run optimization
    print("🔍 Starting Bayesian optimization...")
    start_time = time.time()
    
    result = gp_minimize(
        func=objective,
        dimensions=search_space,
        n_calls=n_calls,
        n_initial_points=n_initial_points,
        acq_func='EI',  # Expected Improvement
        random_state=42,
        kappa=1.96,  # More exploration
        xi=0.01      # Less exploitation bias
    )
    
    end_time = time.time()
    
    # Extract best parameters
    best_weights = {}
    for i, param in enumerate(search_space):
        best_weights[param.name] = result.x[i]
    
    best_win_rate = -result.fun
    
    print("🏆 OPTIMIZATION COMPLETE!")
    print("=" * 60)
    print(f"Time taken: {end_time - start_time:.1f} seconds")
    print(f"Best win rate: {best_win_rate:.3f}")
    print(f"Improvement: {best_win_rate - baseline_performance:.3f}")
    print("\n📋 OPTIMAL WEIGHTS:")
    for param, value in best_weights.items():
        print(f"  {param}: {value:.3f}")
    
    # Test best weights with more games
    print("\n🧪 Testing optimized weights with more games...")
    final_performance = evaluate_weights(best_weights, num_games=150, quiet=False)  # More games for final test
    print(f"Final performance: {final_performance:.3f}")
    
    # Save results
    save_results(best_weights, baseline_performance, final_performance)
    
    return best_weights, final_performance

def save_results(best_weights, baseline_perf, optimized_perf):
    """Save optimization results to file."""
    with open('optimization_results.py', 'w') as f:
        f.write("# Optimized weights for bot_final_v0.py\n")
        f.write("# Generated by Bayesian optimization\n\n")
        f.write(f"BASELINE_PERFORMANCE = {baseline_perf:.4f}\n")
        f.write(f"OPTIMIZED_PERFORMANCE = {optimized_perf:.4f}\n")
        f.write(f"IMPROVEMENT = {optimized_perf - baseline_perf:.4f}\n\n")
        f.write("OPTIMAL_WEIGHTS = {\n")
        for param, value in best_weights.items():
            f.write(f"    '{param}': {value:.4f},\n")
        f.write("}\n\n")
        f.write("# Usage:\n")
        f.write("# from bot_final_v0 import ExamplePlayer\n")
        f.write("# from optimization_results import OPTIMAL_WEIGHTS\n")
        f.write("# optimized_bot = ExamplePlayer(OPTIMAL_WEIGHTS)\n")
    
    print(f"💾 Results saved to optimization_results.py")

def quick_test():
    """Quick test of a few weight combinations."""
    print("🚀 QUICK WEIGHT TESTING")
    print("=" * 40)
    
    test_configs = [
        {"name": "Baseline", "weights": {
            'distance_weight': 1.0, 'danger_weight': 1.0, 'throw_again_bonus': 1.0,
            'capture_bonus': 1.0, 'finishing_bonus': 1.0, 'winning_bonus': 1000.0,
            'early_game_modifier': 1.0, 'shortcut_bonus': 0.0
        }},
        {"name": "Aggressive", "weights": {
            'distance_weight': 1.5, 'danger_weight': 0.5, 'throw_again_bonus': 2.0,
            'capture_bonus': 3.0, 'finishing_bonus': 2.0, 'winning_bonus': 1500.0,
            'early_game_modifier': 1.5, 'shortcut_bonus': 1.0
        }},
        {"name": "Defensive", "weights": {
            'distance_weight': 0.8, 'danger_weight': 2.0, 'throw_again_bonus': 1.0,
            'capture_bonus': 1.0, 'finishing_bonus': 3.0, 'winning_bonus': 2000.0,
            'early_game_modifier': 0.8, 'shortcut_bonus': 0.5
        }}
    ]
    
    for config in test_configs:
        print(f"\n{config['name']} Configuration:")
        performance = evaluate_weights(config['weights'], num_games=30, quiet=False)
        print(f"Performance: {performance:.3f}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Optimize Yut AI strategy weights")
    parser.add_argument("--quick", action="store_true", help="Run quick test instead of full optimization")
    parser.add_argument("--calls", type=int, default=40, help="Number of optimization calls (default: 40)")
    parser.add_argument("--initial", type=int, default=12, help="Number of initial random points (default: 12)")
    
    args = parser.parse_args()
    
    if args.quick:
        quick_test()
    else:
        run_optimization(n_calls=args.calls, n_initial_points=args.initial)

if __name__ == "__main__":
    main()
