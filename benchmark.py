#!/usr/bin/env python3
"""
Algorithm Benchmark Tool
========================

Use this script to benchmark your algorithm against others and
get detailed performance statistics.
"""

import sys
import time
import argparse
from pathlib import Path
import importlib

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

import yut.engine
import yut_utils


def get_algorithm(module_name, class_name=None):
    """Load an algorithm from a module."""
    try:
        module = importlib.import_module(module_name)
        
        if class_name is None:
            # Try common class names
            for name in ['MyAlgo', 'ExamplePlayer', 'bot']:
                if hasattr(module, name):
                    return getattr(module, name)()
            raise AttributeError("No standard algorithm class found")
        else:
            return getattr(module, class_name)()
            
    except Exception as e:
        print(f"❌ Failed to load {module_name}.{class_name or '?'}: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Benchmark Yut AI algorithms")
    parser.add_argument("algorithm", help="Algorithm module to test (e.g., my_algo_template)")
    parser.add_argument("--class", dest="class_name", help="Algorithm class name (default: auto-detect)")
    parser.add_argument("--opponent", default="example_player", help="Opponent module (default: example_player)")
    parser.add_argument("--opponent-class", help="Opponent class name (default: auto-detect)")
    parser.add_argument("--games", type=int, default=100, help="Number of games per matchup (default: 100)")
    parser.add_argument("--quick", action="store_true", help="Quick test with fewer games")
    parser.add_argument("--detailed", action="store_true", help="Show detailed game-by-game results")
    parser.add_argument("--save-log", help="Save a sample game log to file")
    
    args = parser.parse_args()
    
    if args.quick:
        args.games = 20
    
    print("🎯 YUT AI ALGORITHM BENCHMARK")
    print("=" * 50)
    
    # Load algorithms
    print(f"Loading {args.algorithm}...")
    my_algo = get_algorithm(args.algorithm, args.class_name)
    if my_algo is None:
        return 1
    print(f"✅ Loaded: {my_algo.name()}")
    
    print(f"Loading {args.opponent}...")
    opponent = get_algorithm(args.opponent, args.opponent_class)
    if opponent is None:
        return 1
    print(f"✅ Loaded: {opponent.name()}")
    
    print(f"\n🏆 BENCHMARK: {my_algo.name()} vs {opponent.name()}")
    print(f"Games per matchup: {args.games}")
    print("-" * 50)
    
    # Run detailed benchmark
    results = yut_utils.benchmark_algorithm(
        lambda: get_algorithm(args.algorithm, args.class_name),
        args.opponent,
        args.games,
        quiet=False
    )
    
    print("\n📊 DETAILED RESULTS")
    print("-" * 30)
    print(f"Algorithm: {results['algorithm_name']}")
    print(f"Opponent:  {results['baseline_name']}")
    print(f"Total games: {results['games_total']}")
    print(f"Games won: {results['games_won']}")
    print(f"Overall win rate: {results['overall_win_rate']:.1%}")
    
    # Performance rating
    win_rate = results['overall_win_rate']
    if win_rate >= 0.7:
        rating = "🌟 EXCELLENT"
    elif win_rate >= 0.6:
        rating = "🔥 VERY GOOD"
    elif win_rate >= 0.55:
        rating = "👍 GOOD"
    elif win_rate >= 0.5:
        rating = "⚖️ EVEN"
    elif win_rate >= 0.4:
        rating = "📉 BELOW AVERAGE"
    else:
        rating = "💡 NEEDS WORK"
    
    print(f"Performance: {rating}")
    
    # Player order analysis
    p1_rate = results['win_rate_as_player1']
    p2_rate = results['win_rate_as_player2']
    order_bias = abs(p1_rate - p2_rate)
    
    if order_bias > 0.1:
        better_as = "Player 1" if p1_rate > p2_rate else "Player 2"
        print(f"⚠️ Significant order bias: performs better as {better_as}")
    else:
        print("✅ Consistent performance regardless of player order")
    
    # Save a sample game if requested
    if args.save_log:
        print(f"\n💾 Saving sample game to {args.save_log}...")
        winner, event_logger = yut_utils.debug_game(my_algo, opponent, save_log=args.save_log)
        print(f"Sample game winner: {['Your algorithm', 'Opponent'][winner]}")
    
    # Recommendations
    print(f"\n💡 RECOMMENDATIONS")
    print("-" * 20)
    
    if win_rate < 0.5:
        print("• Focus on improving your evaluation function")
        print("• Study how the opponent makes decisions")
        print("• Consider implementing tree search")
    elif win_rate < 0.6:
        print("• Fine-tune your heuristics")
        print("• Add defensive considerations")
        print("• Optimize for endgame situations")
    elif win_rate < 0.7:
        print("• Look into advanced search techniques")
        print("• Consider opening book or endgame tables")
        print("• Test against stronger opponents")
    else:
        print("• Excellent performance! Try competition submission")
        print("• Test against other strong algorithms")
        print("• Document your approach for the report")
    
    if order_bias > 0.1:
        print(f"• Address player order bias (currently {order_bias:.1%} difference)")
    
    print(f"\n✨ Benchmark complete!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
