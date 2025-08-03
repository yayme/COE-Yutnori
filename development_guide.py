#!/usr/bin/env python3
"""
Yut AI Development Guidelines
============================

This document provides best practices and guidelines for developing
effective Yut AI algorithms for the CoE202 competition.
"""

# Strategy Guidelines for Yut AI Development

BASIC_PRINCIPLES = """
🎯 CORE YUT AI PRINCIPLES
=========================

1. UNDERSTAND THE GAME MECHANICS
   - Yut scores: 1,2,3,4,5,-1 with different probabilities
   - Score -1 (backdo) is ~16.67% likely - plan for it!
   - Score 4 or 5 gives extra turn - maximize value
   - 30 positions on board with shortcuts at 10→22 and 20→26

2. EVALUATION FUNCTION BASICS
   - Distance to goal: closer mals should be weighted more
   - Safety: avoid positions where opponent can capture
   - Opportunity: look for chances to capture opponent
   - Turn advantage: getting extra turns is valuable

3. COMMON MISTAKES TO AVOID
   - Only considering your own mals (ignore opponent)
   - Not planning for backdo (-1) moves
   - Greedy short-term thinking
   - Ignoring capture opportunities
"""

ADVANCED_TECHNIQUES = """
🧠 ADVANCED AI TECHNIQUES
=========================

1. MINIMAX WITH ALPHA-BETA PRUNING
   - Look ahead 2-4 moves depending on time constraints
   - Use transposition tables to cache evaluations
   - Implement iterative deepening for time management

2. MONTE CARLO TREE SEARCH (MCTS)
   - Simulate random games from current position
   - Balance exploration vs exploitation
   - Good for handling probability in yut throws

3. HEURISTIC IMPROVEMENTS
   - Weighted piece values (pieces closer to goal worth more)
   - Safety analysis (avoid vulnerable positions)
   - Tempo considerations (extra turns are valuable)
   - Endgame specialization (different strategy when close to winning)

4. OPENING BOOK / PATTERNS
   - Memorize good opening sequences
   - Recognize common board patterns
   - Pre-compute evaluations for frequent positions
"""

DEBUGGING_TIPS = """
🔧 DEBUGGING YOUR ALGORITHM
===========================

1. USE GAME LOGS
   ```python
   # Enable detailed logging
   winner, logger = debug_game(my_algo, opponent, save_log="debug.log")
   
   # Analyze specific positions
   logger.replay()  # Shows move-by-move analysis
   ```

2. UNIT TEST YOUR EVALUATION
   ```python
   # Test evaluation function with known positions
   from yut.rule import *
   
   def test_evaluation():
       # Create test position
       my_mals = [0, 5, 10, 15]  # Example positions
       opp_mals = [0, 0, 8, 12]
       
       score = my_algo.evaluate_position(my_mals, opp_mals)
       print(f"Position score: {score}")
   ```

3. BENCHMARK AGAINST KNOWN ALGORITHMS
   ```bash
   # Quick benchmark
   python benchmark.py my_algo_template --quick
   
   # Detailed analysis
   python benchmark.py my_algo_template --detailed --games 200
   ```

4. COMMON DEBUGGING SCENARIOS
   - Algorithm too slow: reduce search depth or improve pruning
   - Poor endgame: add specialized endgame evaluation
   - Gets captured often: improve safety analysis
   - Misses captures: add opponent threat detection
"""

EVALUATION_FUNCTION_EXAMPLES = """
💡 EVALUATION FUNCTION EXAMPLES
===============================

1. BASIC DISTANCE-BASED
   ```python
   def evaluate_basic(my_mals, opp_mals):
       my_score = sum(30 - pos for pos in my_mals if pos < 30)
       opp_score = sum(30 - pos for pos in opp_mals if pos < 30)
       return my_score - opp_score
   ```

2. WEIGHTED BY PROGRESS
   ```python
   def evaluate_weighted(my_mals, opp_mals):
       my_score = 0
       for i, pos in enumerate(my_mals):
           if pos < 30:
               # Later pieces worth more
               weight = 1 + i * 0.5
               my_score += weight * (30 - pos)
       # Similar for opponent...
       return my_score - opp_score
   ```

3. WITH SAFETY CONSIDERATION
   ```python
   def evaluate_with_safety(my_mals, opp_mals):
       score = basic_evaluation(my_mals, opp_mals)
       
       # Penalty for vulnerable pieces
       for my_pos in my_mals:
           for opp_pos in opp_mals:
               if can_capture(opp_pos, my_pos):
                   score -= 10  # Safety penalty
       
       return score
   ```

4. COMPREHENSIVE EVALUATION
   ```python
   def evaluate_comprehensive(my_mals, opp_mals):
       # Distance component
       distance_score = calculate_distance_score(my_mals, opp_mals)
       
       # Safety component  
       safety_score = calculate_safety_score(my_mals, opp_mals)
       
       # Capture opportunities
       capture_score = calculate_capture_opportunities(my_mals, opp_mals)
       
       # Win/lose detection
       if all(pos >= 30 for pos in my_mals):
           return 10000  # I win
       if all(pos >= 30 for pos in opp_mals):
           return -10000  # I lose
       
       return distance_score + safety_score + capture_score
   ```
"""

PERFORMANCE_OPTIMIZATION = """
⚡ PERFORMANCE OPTIMIZATION
==========================

1. TIME MANAGEMENT
   - Each move has ~5 second limit
   - Use iterative deepening to guarantee a move
   - Profile your code to find bottlenecks

2. MEMORY OPTIMIZATION
   - Use transposition tables efficiently
   - Implement proper cache size limits
   - Clear caches between games if needed

3. ALGORITHMIC IMPROVEMENTS
   - Move ordering: try promising moves first
   - Pruning: cut off hopeless branches early
   - Lazy evaluation: only compute what you need

4. PROFILING EXAMPLE
   ```python
   import cProfile
   
   def profile_algorithm():
       pr = cProfile.Profile()
       pr.enable()
       
       # Run your algorithm
       benchmark_algorithm(my_algo, "example_player", 10)
       
       pr.disable()
       pr.print_stats(sort='cumulative')
   ```
"""

if __name__ == "__main__":
    print("YUT AI DEVELOPMENT GUIDELINES")
    print("=" * 50)
    print("\nThis file contains comprehensive guidelines for developing")
    print("effective Yut AI algorithms. Import it to access the content:")
    print("\n  from development_guide import *")
    print("  print(BASIC_PRINCIPLES)")
    print("  print(ADVANCED_TECHNIQUES)")
    print("  print(DEBUGGING_TIPS)")
    print("  print(EVALUATION_FUNCTION_EXAMPLES)")
    print("  print(PERFORMANCE_OPTIMIZATION)")
