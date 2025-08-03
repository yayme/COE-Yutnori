"""
Utility Functions for Yut AI Development
========================================

Common utility functions that can be useful when developing Yut AI algorithms.
"""

import numpy as np
import yut.rule
import yut.engine


def precompute_distance_to_goal(depth=5, iterations=10):
    """
    Precompute expected distance to goal from each position.
    
    This creates a heuristic that estimates how many moves it takes
    to reach the goal from any position, accounting for yut probabilities.
    
    Args:
        depth: How deep to look ahead when computing outcomes
        iterations: Number of iterations to refine the estimates
        
    Returns:
        numpy array where distance_to_goal[pos] = expected moves to finish
    """
    distance_to_goal = np.zeros(yut.rule.FINISHED + 1)
    outcomes, probs = yut.rule.enumerate_all_cast_outcomes(depth=depth)
    
    for _ in range(iterations):
        for s in range(yut.rule.FINISHED - 1, -1, -1):
            weighted_sum = 0.0
            for outcome, prob in zip(outcomes, probs):
                pos = s
                for ys in outcome:
                    pos = yut.rule.next_position(pos, ys, True)
                weighted_sum += (1 + distance_to_goal[pos]) * prob
            distance_to_goal[s] = weighted_sum
    
    return distance_to_goal


def evaluate_position_simple(my_positions, enemy_positions, distance_to_goal=None):
    """
    Simple position evaluation function.
    
    Args:
        my_positions: Your mal positions
        enemy_positions: Enemy mal positions  
        distance_to_goal: Precomputed distance array (optional)
        
    Returns:
        Float score (positive good for you, negative good for enemy)
    """
    if distance_to_goal is None:
        # Fallback to simple distance if no precomputed heuristic
        my_score = sum(30 - pos for pos in my_positions if pos < 30)
        enemy_score = sum(30 - pos for pos in enemy_positions if pos < 30)
        return enemy_score - my_score
    
    # Account for mals grouped together (they move slower)
    my_duplicates = [sum(np == p for np in my_positions) for p in my_positions]
    enemy_duplicates = [sum(np == p for np in enemy_positions) for p in enemy_positions]
    
    # Multipliers for grouped mals (more mals together = slower)
    multipliers = [1, 1, 0.7, 0.4, 0.3]
    
    my_score = sum(distance_to_goal[p] * (multipliers[np] if p != 0 else 1) 
                   for p, np in zip(my_positions, my_duplicates))
    enemy_score = sum(distance_to_goal[p] * (multipliers[np] if p != 0 else 1) 
                      for p, np in zip(enemy_positions, enemy_duplicates))
    
    return enemy_score - my_score


def get_all_legal_moves(my_positions, enemy_positions, available_yutscores):
    """
    Get all legal moves from current position.
    
    Args:
        my_positions: Your mal positions
        enemy_positions: Enemy mal positions
        available_yutscores: Available yut scores
        
    Returns:
        List of (mal_index, yutscore, shortcut, result) tuples
        where result is (legal, new_my_pos, new_enemy_pos, caught)
    """
    legal_moves = []
    
    for mal_index, mal_pos in enumerate(my_positions):
        if mal_pos == yut.rule.FINISHED:
            continue
            
        for yutscore in available_yutscores:
            for shortcut in [True, False]:
                result = yut.rule.make_move(
                    my_positions, enemy_positions, mal_index, yutscore, shortcut
                )
                legal, new_my_pos, new_enemy_pos, caught = result
                
                if legal:
                    legal_moves.append((mal_index, yutscore, shortcut, result))
    
    return legal_moves


def count_finished_mals(positions):
    """Count how many mals have finished."""
    return sum(1 for pos in positions if pos == yut.rule.FINISHED)


def count_mals_at_start(positions):
    """Count how many mals are still at the starting position."""
    return sum(1 for pos in positions if pos == 0)


def is_game_over(my_positions, enemy_positions):
    """Check if game is over (someone won)."""
    return (count_finished_mals(my_positions) == 4 or 
            count_finished_mals(enemy_positions) == 4)


def get_vulnerability_score(my_positions, enemy_positions):
    """
    Calculate how vulnerable your mals are to being caught.
    
    Returns higher score if you're in more danger.
    """
    proba = yut.rule._prob_yutscores
    vulnerability = 0
    
    for my_pos in my_positions:
        if my_pos == 0 or my_pos == yut.rule.FINISHED:
            continue
            
        for enemy_pos in enemy_positions:
            if enemy_pos == 0 or enemy_pos == yut.rule.FINISHED:
                continue
                
            distance = abs(my_pos - enemy_pos)
            if 1 <= distance <= 5:
                # Enemy could potentially catch us
                vulnerability += proba[distance - 1]
    
    return vulnerability


def run_quick_tournament(player1, player2, num_games=20, quiet=False):
    """
    Run a quick tournament between two players.
    
    Args:
        player1, player2: Player instances
        num_games: Number of games to play
        quiet: If True, don't print progress
        
    Returns:
        (player1_wins, player2_wins, win_rate)
    """
    engine = yut.engine.GameEngine()
    player1_wins = 0
    
    if not quiet:
        print(f"Tournament: {player1.name()} vs {player2.name()} ({num_games} games)")
    
    for i in range(num_games):
        try:
            winner = engine.play(player1, player2, seed=i)
            if winner == 0:
                player1_wins += 1
        except Exception as e:
            if not quiet:
                print(f"Game {i+1} failed: {e}")
            continue
    
    player2_wins = num_games - player1_wins
    win_rate = player1_wins / num_games
    
    if not quiet:
        print(f"Results: {player1_wins}-{player2_wins} ({win_rate:.1%})")
    
    return player1_wins, player2_wins, win_rate


def benchmark_algorithm(algorithm_class, baseline_module="example_player", 
                       num_games=50, quiet=False):
    """
    Benchmark an algorithm against the baseline.
    
    Args:
        algorithm_class: Your algorithm class
        baseline_module: Module name for baseline (default: example_player)
        num_games: Number of games to play
        quiet: If True, minimal output
        
    Returns:
        Dictionary with benchmark results
    """
    import importlib
    
    # Import baseline
    baseline_mod = importlib.import_module(baseline_module)
    baseline = baseline_mod.ExamplePlayer()
    
    # Create your algorithm
    my_algo = algorithm_class()
    
    if not quiet:
        print(f"Benchmarking {my_algo.name()} vs {baseline.name()}")
    
    # Run tournament both ways
    p1_wins, p2_wins, win_rate_as_p1 = run_quick_tournament(
        my_algo, baseline, num_games, quiet=True
    )
    
    p2_wins_2, p1_wins_2, win_rate_as_p2 = run_quick_tournament(
        baseline, my_algo, num_games, quiet=True
    )
    win_rate_as_p2 = 1 - win_rate_as_p2  # Flip since we were player 2
    
    overall_win_rate = (win_rate_as_p1 + win_rate_as_p2) / 2
    
    results = {
        'algorithm_name': my_algo.name(),
        'baseline_name': baseline.name(),
        'num_games': num_games * 2,
        'win_rate_as_player1': win_rate_as_p1,
        'win_rate_as_player2': win_rate_as_p2,
        'overall_win_rate': overall_win_rate,
        'games_won': p1_wins + p1_wins_2,
        'games_total': num_games * 2
    }
    
    if not quiet:
        print(f"Win rate as Player 1: {win_rate_as_p1:.1%}")
        print(f"Win rate as Player 2: {win_rate_as_p2:.1%}")
        print(f"Overall win rate: {overall_win_rate:.1%}")
        
        if overall_win_rate > 0.6:
            print("🎉 Excellent performance!")
        elif overall_win_rate > 0.5:
            print("👍 Good performance!")
        else:
            print("📈 Room for improvement")
    
    return results


def debug_game(player1, player2, seed=42, save_log=None):
    """
    Run a single game with detailed logging for debugging.
    
    Args:
        player1, player2: Player instances
        seed: Random seed for reproducibility
        save_log: Optional filename to save game log
        
    Returns:
        (winner, event_logger)
    """
    engine = yut.engine.GameEngine()
    event_logger = yut.engine.EventLogger()
    
    print(f"Debug game: {player1.name()} vs {player2.name()} (seed={seed})")
    
    winner = engine.play(player1, player2, seed=seed, 
                        game_event_listener=event_logger)
    
    print(f"Winner: {['Player 1', 'Player 2'][winner]} ({[player1.name(), player2.name()][winner]})")
    print(f"Total turns: {len(event_logger.events)}")
    
    if save_log:
        event_logger.save(save_log)
        print(f"Game saved to {save_log}")
    
    return winner, event_logger


# Pre-computed distance to goal (computed once when module is imported)
DEFAULT_DISTANCE_TO_GOAL = precompute_distance_to_goal()


if __name__ == "__main__":
    # Demo the utilities
    print("Yut AI Utilities Demo")
    print("====================")
    
    # Show distance to goal for some positions
    print("\nDistance to goal from various positions:")
    for pos in [0, 5, 10, 15, 20, 25, 29]:
        dist = DEFAULT_DISTANCE_TO_GOAL[pos]
        print(f"  Position {pos:2d}: {dist:.2f} expected moves")
    
    # Show some legal moves
    print("\nSample legal moves from starting position:")
    moves = get_all_legal_moves((0,0,0,0), (0,0,0,0), [1,2,3])
    for i, (mal, score, shortcut, result) in enumerate(moves[:5]):
        legal, new_pos, _, caught = result
        print(f"  Move {i+1}: mal {mal}, score {score}, shortcut {shortcut} -> {new_pos}")
    
    print(f"\nTotal legal moves: {len(moves)}")
    print("\nUtilities ready for use!")
