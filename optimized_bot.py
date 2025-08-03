#!/usr/bin/env python3
"""
Optimized Bot Final v0
======================

Uses the optimal weights found through Bayesian optimization
to maximize performance against the baseline algorithm.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from bot_final_v0 import ExamplePlayer as BaseBot
from optimization_results import OPTIMAL_WEIGHTS

class OptimizedBot(BaseBot):
    def __init__(self):
        super().__init__(weights=OPTIMAL_WEIGHTS)
    
    def name(self):
        return "OptimizedBot"

if __name__ == "__main__":
    import yut.engine
    import example_player
    
    print("🎯 Testing Optimized Bot Performance")
    print("=" * 50)
    
    optimized = OptimizedBot()
    baseline = example_player.ExamplePlayer()
    engine = yut.engine.GameEngine()
    
    wins = 0
    total_games = 100
    
    print(f"Playing {total_games} games against baseline...")
    
    for seed in range(total_games):
        winner = engine.play(optimized, baseline, seed=seed + 30000)
        if winner == 0:
            wins += 1
        
        if (seed + 1) % 20 == 0:
            current_rate = wins / (seed + 1)
            print(f"After {seed + 1} games: {current_rate:.3f} win rate")
    
    final_rate = wins / total_games
    print(f"\n🏆 Final Results:")
    print(f"Win rate: {final_rate:.3f} ({wins}/{total_games})")
    print(f"Performance improvement: {final_rate - 0.480:.3f}")
    
    if final_rate > 0.55:
        print("🌟 Excellent performance!")
    elif final_rate > 0.52:
        print("👍 Good improvement!")
    else:
        print("📈 Some improvement, but room for more optimization")
