"""
Simple AI Template for Yut Game
===============================

This is a template for creating your own Yut AI algorithm.
Copy this file and modify the MyAlgo class to implement your strategy.

Author: [Your Name]
Team ID: [Your Team ID]
Date: [Date]
"""

import numpy as np
import yut.engine
import yut.rule


class MyAlgo(yut.engine.Player):
    """
    Template AI player for Yut game.
    
    Replace this implementation with your own algorithm.
    """
    
    def __init__(self):
        """Initialize your algorithm."""
        # Add any initialization code here
        self.game_count = 0
        
    def name(self):
        """Return the name of your algorithm."""
        return "MyAlgoTemplate"
    
    def reset(self, random_state):
        """
        Called at the start of each game.
        
        Args:
            random_state: Random state for reproducible randomness
        """
        self.game_count += 1
        # Add any per-game initialization here
        
    def action(self, state):
        """
        Main decision function - choose which mal to move and how.
        
        Args:
            state: Tuple of (turn, my_positions, enemy_positions, available_yutscores)
                - turn: Current turn number
                - my_positions: Tuple of 4 integers (positions of your mals, 0-30)
                - enemy_positions: Tuple of 4 integers (opponent's mal positions)
                - available_yutscores: List of available yut scores to use
        
        Returns:
            Tuple of (mal_to_move, yutscore_to_use, shortcut, debug_msg)
                - mal_to_move: Index of mal to move (0-3)
                - yutscore_to_use: Yut score to use (must be from available_yutscores)
                - shortcut: Boolean, whether to take shortcuts when possible
                - debug_msg: String, optional debug message
        """
        turn, my_positions, enemy_positions, available_yutscores = state
        
        # Simple strategy: evaluate all possible moves and pick the best
        best_score = float('-inf')
        best_move = None
        
        for mal_index, mal_position in enumerate(my_positions):
            # Skip mals that have already finished
            if mal_position == yut.rule.FINISHED:
                continue
                
            for yutscore in available_yutscores:
                for shortcut in [True, False]:
                    # Check if this move is legal
                    legal_move, new_my_pos, new_enemy_pos, caught = yut.rule.make_move(
                        my_positions, enemy_positions, mal_index, yutscore, shortcut
                    )
                    
                    if legal_move:
                        # Evaluate this move
                        score = self.evaluate_move(
                            my_positions, enemy_positions,
                            new_my_pos, new_enemy_pos,
                            caught, shortcut
                        )
                        
                        # Keep track of best move
                        if score > best_score:
                            best_score = score
                            best_move = (mal_index, yutscore, shortcut)
        
        # Return best move found
        if best_move:
            mal_to_move, yutscore_to_use, shortcut = best_move
            debug_msg = f"Score: {best_score:.2f}"
        else:
            # Fallback if no legal moves (shouldn't happen)
            mal_to_move = 0
            yutscore_to_use = available_yutscores[0]
            shortcut = True
            debug_msg = "No legal moves found!"
            
        return mal_to_move, yutscore_to_use, shortcut, debug_msg
    
    def evaluate_move(self, old_my_pos, old_enemy_pos, new_my_pos, new_enemy_pos, 
                     caught, shortcut):
        """
        Evaluate how good a move is.
        
        Args:
            old_my_pos, old_enemy_pos: Positions before the move
            new_my_pos, new_enemy_pos: Positions after the move
            caught: Number of enemy mals caught
            shortcut: Whether shortcut was used
            
        Returns:
            Float score (higher is better)
        """
        score = 0
        
        # Basic scoring based on progress toward goal
        old_progress = sum(30 - pos for pos in old_my_pos if pos < 30)
        new_progress = sum(30 - pos for pos in new_my_pos if pos < 30)
        progress_gain = old_progress - new_progress  # How much closer to finish
        score += progress_gain * 1.0
        
        # Bonus for catching enemy mals
        score += caught * 5.0
        
        # Small bonus for finishing a mal
        finished_mals = sum(1 for pos in new_my_pos if pos == yut.rule.FINISHED)
        old_finished = sum(1 for pos in old_my_pos if pos == yut.rule.FINISHED)
        if finished_mals > old_finished:
            score += 10.0
            
        # Small bonus for using shortcuts
        if shortcut:
            score += 0.5
            
        # Consider enemy positions (simple defensive play)
        enemy_progress = sum(30 - pos for pos in new_enemy_pos if pos < 30)
        score -= enemy_progress * 0.1  # Slight penalty if enemy is close
        
        return score
    
    def on_my_action(self, state, my_action, result):
        """
        Called after you make a move (optional debugging function).
        
        Args:
            state: Game state when action was taken
            my_action: Action you chose
            result: Result of the action
        """
        # Optional: Add learning or debugging code here
        pass
    
    def on_enemy_action(self, state, enemy_action, result):
        """
        Called after opponent makes a move (optional debugging function).
        
        Args:
            state: Game state when opponent acted
            enemy_action: Action opponent chose
            result: Result of opponent's action
        """
        # Optional: Add learning or debugging code here
        pass


def test_algorithm():
    """Test the algorithm against the baseline."""
    import example_player
    
    my_algo = MyAlgo()
    baseline = example_player.ExamplePlayer()
    engine = yut.engine.GameEngine()
    
    wins = 0
    num_games = 50
    
    print(f"Testing {my_algo.name()} vs {baseline.name()}...")
    
    for i in range(num_games):
        winner = engine.play(my_algo, baseline, seed=i)
        if winner == 0:
            wins += 1
            
        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{num_games} games completed...")
    
    win_rate = wins / num_games
    print(f"Results: {wins}/{num_games} wins ({win_rate:.1%})")
    
    if win_rate > 0.5:
        print("🎉 Your algorithm beats the baseline!")
    else:
        print("📈 Try improving your evaluation function!")
        
    return win_rate


if __name__ == "__main__":
    # Run test when script is executed directly
    test_algorithm()
