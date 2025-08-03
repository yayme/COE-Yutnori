# Yut AI - CoE202 Final Project

A Korean traditional board game (Yut) AI competition project where students implement intelligent players to compete against each other.

## 🎮 Game Overview

**Yut** is a traditional Korean board game played with four wooden sticks. Players race their pieces (called "mal") around the board to reach the finish line first.

### Game Rules
- **Yut Scores**: 6 possible values with different probabilities:
  - `1` ('do') - 11.52%
  - `2` ('gae') - 34.56% 
  - `3` ('geol') - 34.56%
  - `4` ('yut') - 12.96%
  - `5` ('mo') - 2.56%
  - `-1` ('backdo') - 3.84%

- **Board Positions**: 30 positions total (0-29), with finish at position 30
- **Shortcuts**: Available at positions 5→13, 10→11, 15→23
- **Winning**: First player to get all 4 mals to position 30 wins
- **Special Rules**:
  - 'Yut' (4) or 'mo' (5) gives extra turn
  - Catching opponent's mal gives extra turn (but not if using 'yut'/'mo')
  - Multiple mals at same position move together
  - 'Backdo' (-1) moves backwards with special rules

## 📁 Project Structure

```
coe202yetnuri/
├── README.md                    # This file
├── instruction.ipynb           # Detailed project guidelines
├── game.log                    # Game replay logs
├── yut/                        # Core game engine
│   ├── engine.py              # Game engine and player framework
│   └── rule.py                # Game rules and utilities
├── example_player.py          # Basic AI implementation
├── interactive_player.py      # Human player interface
├── algo_202406.py            # Competition algorithm (template)
├── bot_final_v0.py           # Advanced AI implementation
├── botv2.py                  # Minimax AI with alpha-beta pruning
├── Alternate_tree.py         # Tree search AI variant
├── alternate_tree2_check.py  # Tree search with improvements
├── sandbox2.py               # Experimental algorithms
└── self_play_update.py       # Self-play optimization
```

## 🚀 Quick Start

### Test Your Algorithm
```bash
# Run comprehensive tests
python test_framework.py

# Quick benchmark against baseline
python benchmark.py my_algo_template --quick

# Play against AI interactively
python -c "import interactive_player; interactive_player.play_game()"
```



### Basic Player Structure

```python
import yut.engine

class MyAlgo(yut.engine.Player):
    def name(self):
        return "MyAlgorithmName"
    
    def reset(self, random_state):
        """Called at start of each game"""
        pass
    
    def action(self, state):
        """Main decision function"""
        turn, my_positions, enemy_positions, available_yutscores = state
        
        # Your AI logic here
        mal_to_move = 0  # Which mal to move (0-3)
        yutscore_to_use = available_yutscores[0]  # Which yut score to use
        shortcut = True  # Whether to take shortcuts
        debug_msg = ""  # Optional debug message
        
        return mal_to_move, yutscore_to_use, shortcut, debug_msg
```

### State Information

- **`turn`**: Current turn number
- **`my_positions`**: Your 4 mals' positions (0-30)
- **`enemy_positions`**: Opponent's 4 mals' positions (0-30)
- **`available_yutscores`**: List of yut scores you can use this turn

### Advanced Features (Optional)

```python
def on_my_action(self, state, my_action, result):
    """Called after you make a move - useful for learning"""
    pass

def on_enemy_action(self, state, enemy_action, result):
    """Called after opponent makes a move - useful for adaptation"""
    pass
```

## 🛠 Strategy Analysis & Performance

### Performance Benchmarks vs Baseline (example_player.py)

| Strategy | Win Rate | Performance | Key Strengths | Weaknesses |
|----------|----------|-------------|---------------|------------|
| **bot_final_v0.py** | 52.5% | ⚖️ EVEN | Distance heuristics + danger analysis | Player order bias (15%) |
| **sandbox2.py** | 50.0% | ⚖️ EVEN | Shortcut awareness + position weighting | Inconsistent performance |
| **alternate_tree2_check.py** | 42.5% | 📉 BELOW AVERAGE | Tree search approach | Poor optimization |
| **botv2.py** | 22.5% | 💡 NEEDS WORK | Minimax + alpha-beta + transposition | High order bias (35%) |
| **Alternate_tree.py** | 10.0% | 💡 NEEDS WORK | Recursive tree search | Poor evaluation function |

### Strategy Deep Dive

#### 1. **bot_final_v0.py** - Advanced Heuristic Strategy ✅
**Core Approach**: Distance-based evaluation with danger analysis
```python
# Key components:
- distance_to_goal precomputation using expected values
- Danger() function for capture threat assessment  
- Early game piece advancement prioritization
- Duplicate piece handling with multipliers [1, 1, 0.7, 0.4, 0.3]
```
**Strengths**: 
- Strong positional understanding
- Accounts for capture threats
- Good early game strategy
**Improvements Needed**: 
- Address player order dependency
- Better endgame optimization

#### 2. **sandbox2.py** - Shortcut-Aware Strategy ⚖️
**Core Approach**: Enhanced distance evaluation with shortcut incentives
```python
# Key features:
- Shortcut position bonuses (positions 5, 10, 15)
- Weighted piece valuation by game phase
- Turn-based strategy adaptation (early vs late game)
```
**Strengths**:
- Recognizes shortcut value
- Adaptive piece prioritization  
**Improvements Needed**:
- More sophisticated capture analysis
- Better defensive positioning

#### 3. **botv2.py** - Minimax Tree Search 🌲
**Core Approach**: Game tree search with alpha-beta pruning
```python
# Implementation details:
- Minimax with transposition table caching
- Alpha-beta pruning for efficiency
- Limited depth search (maxdepth=1)
- State hashing for memoization
```
**Strengths**:
- Theoretically sound approach
- Caching optimization
**Critical Issues**:
- Depth too shallow (only 1 level)
- Poor evaluation function
- Severe player order bias

#### 4. **Alternate_tree.py** - Basic Tree Search 🌱
**Core Approach**: Simple recursive tree search
```python
# Strategy elements:
- Expected value distance computation
- Basic duplicate piece handling
- Minimal danger assessment
```
**Major Weaknesses**:
- Overly simplistic evaluation
- No meaningful tree search depth
- Poor move selection criteria

## 🧰 Winning Strategy Development

### Strategic Framework

#### Phase-Based Strategy
```python
def phase_strategy(turn, my_positions, enemy_positions):
    finished_count = sum(1 for pos in my_positions if pos >= 30)
    
    if turn <= 6:  # Early game
        return "aggressive_advancement"  # Get pieces out quickly
    elif finished_count >= 2:  # Late game  
        return "defensive_blocking"  # Block opponent, finish remaining
    else:  # Mid game
        return "balanced_approach"  # Offense + defense balance
```

#### Key Strategic Concepts
- **Early game**: Aggressive piece advancement, utilize extra turns
- **Mid game**: Shortcut utilization, capture opportunities, defensive positioning
- **Late game**: Finishing priority, opponent blocking, risk minimization
- **Capturing**: Extra turns are game-changing - always prioritize when safe
- **Risk management**: Avoid unnecessary exposure, especially in endgame
- **Probability awareness**: Account for backdo (-1) in all planning

### Proven Evaluation Components

#### 1. Distance-to-Goal with Expected Values
```python
# Precompute expected moves to finish from each position
distance_to_goal = np.zeros(31)
outcomes, probs = yut.rule.enumerate_all_cast_outcomes(depth=5)

for _ in range(10):  # Iterate until convergence
    for pos in range(29, -1, -1):
        expected_moves = 0.0
        for outcome, prob in zip(outcomes, probs):
            final_pos = pos
            for yut_score in outcome:
                final_pos = yut.rule.next_position(final_pos, yut_score, True)
            expected_moves += (1 + distance_to_goal[final_pos]) * prob
        distance_to_goal[pos] = expected_moves
```

#### 2. Capture Threat Analysis
```python
def danger_assessment(my_positions, enemy_positions):
    danger_score = 0
    yut_probabilities = yut.rule._prob_yutscores
    
    for my_pos in my_positions:
        for enemy_pos in enemy_positions:
            distance = abs(my_pos - enemy_pos)
            if 1 <= distance <= 5:  # Within capture range
                capture_prob = yut_probabilities[distance - 1]
                danger_score += (enemy_pos - my_pos) * capture_prob
    
    return danger_score
```

#### 3. Duplicate Piece Optimization
```python
def handle_duplicates(positions):
    # Pieces at same position move together - less flexibility
    duplicates = [sum(1 for p in positions if p == pos) for pos in positions]
    multipliers = [1.0, 1.0, 0.7, 0.4, 0.3]  # Diminishing returns
    
    return [(multipliers[min(dup, 4)] if pos > 0 else 1.0) 
            for pos, dup in zip(positions, duplicates)]
```

## 🔧 Strategy Implementation Guide

### Building a Competitive Algorithm

#### 1. Start with Proven Foundation
```python
class WinningStrategy(yut.engine.Player):
    def __init__(self):
        self.distance_to_goal = self.precompute_distances()
        self.yut_probs = yut.rule._prob_yutscores
        
    def action(self, state):
        turn, my_pos, enemy_pos, yut_scores = state
        
        best_score = float('-inf')
        best_action = None
        
        for mal_idx, mal_pos in enumerate(my_pos):
            if mal_pos >= 30: continue
            
            for yut_score in yut_scores:
                for shortcut in [True, False]:
                    score = self.evaluate_move(
                        my_pos, enemy_pos, mal_idx, yut_score, shortcut, turn
                    )
                    if score > best_score:
                        best_score = score
                        best_action = (mal_idx, yut_score, shortcut)
        
        return best_action[0], best_action[1], best_action[2], ""
```

#### 2. Advanced Optimization Techniques
- **Tree Search**: Implement 2-3 ply lookahead for critical positions
- **Opening Book**: Memorize optimal first 10 moves
- **Endgame Tables**: Precompute winning moves when 3+ pieces finished
- **Parameter Tuning**: Use scipy.optimize for heuristic weights
- **Ensemble Methods**: Combine multiple evaluation functions

#### 3. Performance Optimization
```bash
# Profile your algorithm
python -m cProfile -s cumulative benchmark.py your_algo --quick

# Key optimization areas:
- Reduce move generation overhead
- Cache expensive evaluations  
- Limit tree search depth intelligently
- Use numpy for vectorized operations
```

### Common Implementation Mistakes

#### ❌ **Poor Strategy Choices**
- Ignoring capture opportunities
- Not adapting to game phase
- Overcommitting to risky advances
- Neglecting defensive positioning

#### ❌ **Technical Issues**  
- Deep tree search without time limits
- No transposition table caching
- Inefficient move generation
- Player order bias in evaluation

#### ✅ **Best Practices**
- Always take shortcuts when beneficial
- Prioritize extra turns (capturing, yut/mo scores)
- Adapt strategy based on score differential
- Balance risk vs reward in piece positioning

## 🐛 Common Issues & Fixes

### Algorithm Problems
- **Low win rate**: Improve evaluation function, add lookahead search
- **Inconsistent performance**: Check for randomness, ensure proper reset()
- **Slow execution**: Reduce search depth, optimize computations
- **Gets captured often**: Add safety analysis to evaluation

### Implementation Issues
- **Import errors**: Ensure your algorithm file is in the project directory
- **Invalid moves**: Use benchmark tool to debug illegal move attempts
- **Timeout errors**: Reduce computational complexity per move

## 📚 Advanced Strategy Examples

### Complete Winning Algorithm Template
```python
class AdvancedStrategy(yut.engine.Player):
    def __init__(self):
        self.distance_to_goal = self.precompute_expected_distances()
        self.transposition_table = {}
        self.yut_probs = yut.rule._prob_yutscores
        
    def evaluate_comprehensive(self, my_pos, enemy_pos, turn, throw_again):
        # Multi-component evaluation
        distance_score = self.distance_component(my_pos, enemy_pos)
        safety_score = self.safety_component(my_pos, enemy_pos) 
        capture_score = self.capture_opportunities(my_pos, enemy_pos)
        phase_score = self.phase_adaptation(my_pos, enemy_pos, turn)
        
        # Win/lose detection
        if all(pos >= 30 for pos in my_pos): return 10000
        if all(pos >= 30 for pos in enemy_pos): return -10000
        
        return distance_score + safety_score + capture_score + phase_score
        
    def distance_component(self, my_pos, enemy_pos):
        my_score = sum(self.distance_to_goal[pos] for pos in my_pos if pos < 30)
        enemy_score = sum(self.distance_to_goal[pos] for pos in enemy_pos if pos < 30)
        return enemy_score - my_score
        
    def safety_component(self, my_pos, enemy_pos):
        danger = 0
        for my_p in my_pos:
            for enemy_p in enemy_pos:
                dist = abs(my_p - enemy_p)
                if 1 <= dist <= 5:
                    danger += self.yut_probs[dist-1] * 20  # Vulnerability penalty
        return -danger
        
    def capture_opportunities(self, my_pos, enemy_pos):
        opportunities = 0
        for my_p in my_pos:
            for enemy_p in enemy_pos:
                dist = abs(enemy_p - my_p)
                if 1 <= dist <= 5:
                    opportunities += self.yut_probs[dist-1] * 30  # Capture bonus
        return opportunities
```

### Minimax Implementation (Fixed)
```python
def minimax_search(self, state, depth, maximizing, alpha=-float('inf'), beta=float('inf')):
    my_pos, enemy_pos, available_scores = state
    
    # Terminal conditions
    if depth == 0 or self.is_terminal(my_pos, enemy_pos):
        return self.evaluate_comprehensive(my_pos, enemy_pos, 0, False)
    
    if maximizing:
        max_eval = -float('inf')
        for move in self.generate_moves(my_pos, available_scores):
            new_state = self.apply_move(state, move)
            eval_score = self.minimax_search(new_state, depth-1, False, alpha, beta)
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha: break  # Alpha-beta pruning
        return max_eval
    else:
        min_eval = float('inf')
        for move in self.generate_moves(enemy_pos, available_scores):
            new_state = self.apply_enemy_move(state, move)
            eval_score = self.minimax_search(new_state, depth-1, True, alpha, beta)
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            if beta <= alpha: break
        return min_eval
```

### Probability-Aware Planning
```python
def expected_value_move(self, my_pos, enemy_pos, mal_idx, shortcut):
    expected_score = 0
    
    for yut_score, probability in zip(range(-1, 6), self.yut_probs):
        if yut_score == 0: continue
        
        # Simulate move outcome
        legal, new_my_pos, new_enemy_pos, captured = yut.rule.make_move(
            my_pos, enemy_pos, mal_idx, yut_score, shortcut
        )
        
        if legal:
            # Account for extra turn from captures or yut/mo
            extra_turn = captured > 0 or yut_score in [4, 5]
            move_value = self.evaluate_position(new_my_pos, new_enemy_pos)
            
            if extra_turn:
                # Recursively evaluate extra turn (simplified)
                move_value += self.best_follow_up_score(new_my_pos, new_enemy_pos) * 0.5
                
            expected_score += move_value * probability
    
    return expected_score
```

## 🏆 Advanced Techniques

- **Monte Carlo Tree Search (MCTS)**
- **Neural Network Evaluation**
- **Opening Book/Endgame Tables**
- **Genetic Algorithm Parameter Tuning**
- **Ensemble Methods**

## 🛠 Additional Tools

### Test Framework
Run the comprehensive test suite:
```bash
python test_framework.py
```

This will verify:
- ✅ Basic game functionality
- ✅ Algorithm imports and execution
- ✅ Game logging system
- ✅ Rule validation
- ✅ Visualization tools
- ✅ Tournament system

### Algorithm Benchmarking
Use the benchmark tool to test your algorithm:
```bash
# Quick benchmark (20 games)
python benchmark.py my_algo_template --quick

# Detailed benchmark (100 games) 
python benchmark.py my_algo_template --detailed

# Save a sample game log
python benchmark.py my_algo_template --save-log debug.log

# Test against different opponent
python benchmark.py my_algo_template --opponent botv2
```




### Utility Functions
The `yut_utils.py` file provides helpful utilities:
- `debug_game()` - Play a single game with detailed logging
- `benchmark_algorithm()` - Compare your algorithm against others
- `visualize_game()` - Create visual game replays

---

