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
| **bot_final_v0.py** | **56.5%** | 👍 **GOOD** | Distance heuristics + danger analysis | Minor endgame optimization needed |
| **optimized_bot.py** | **56.5%** | 👍 **GOOD** | Bayesian-optimized weights, consistent | Focused parameter tuning |
| **sandbox2.py** | 50.0% | ⚖️ EVEN | Shortcut awareness + position weighting | Inconsistent performance |
| **alternate_tree2_check.py** | 42.5% | 📉 BELOW AVERAGE | Tree search approach | Poor optimization |
| **botv2.py** | 22.5% | 💡 NEEDS WORK | Minimax + alpha-beta + transposition | High order bias (35%) |
| **Alternate_tree.py** | 10.0% | 💡 NEEDS WORK | Recursive tree search | Poor evaluation function |

*Note: bot_final_v0.py tested with 400 games, optimized_bot.py uses focused Bayesian optimization*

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
**Performance**: **56.5% win rate** (400 games tested)
**Strengths**: 
- Strong positional understanding
- Accounts for capture threats
- Good early game strategy
- **No player order bias** (consistent performance)
**Improvements Needed**: 
- Minor endgame optimization opportunities
- Could benefit from deeper tree search in critical positions

#### 1b. **optimized_bot.py** - Bayesian Optimized Strategy ✅
**Core Approach**: Same as bot_final_v0.py but with optimized weights
```python
# Optimized weights found through Bayesian search:
- distance_weight: 0.714 (reduced distance focus)
- capture_bonus: 2.369 (aggressive capturing)
- throw_again_bonus: 2.182 (prioritize extra turns)  
- winning_bonus: 1489.6 (strong endgame)
- shortcut_bonus: 0.649 (utilize shortcuts)
```
**Performance**: **56.5% win rate** (200 games tested)
**Methodology**: Focused parameter search with realistic ranges, 40-game evaluations
**Key Insight**: Aggressive capture strategy with balanced distance evaluation optimal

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
- **Parameter Tuning**: Use Bayesian optimization for heuristic weights
- **Ensemble Methods**: Combine multiple evaluation functions

#### 3. Bayesian Weight Optimization
```bash
# Run parameter optimization (requires scikit-optimize)
python optimize_weights.py --calls 40 --initial 12

# Quick test of different configurations
python optimize_weights.py --quick

# Use the optimized bot
python benchmark.py optimized_bot --class OptimizedBot --detailed
```

**Methodology**: The optimization uses focused search ranges based on original heuristic values:
- **Search Space**: 8 parameters with realistic ranges (±100% of original values)
- **Evaluation**: 40 games per evaluation (20 as P1, 20 as P2) for balanced assessment
- **Acquisition Function**: Expected Improvement (EI) with increased exploration (kappa=1.96)
- **Final Validation**: 300 games for robust performance measurement

**Results**: Achieved 56.5% win rate (vs 49.3% baseline) with optimal weights:
- `distance_weight`: 0.714 (reduced focus on pure distance)
- `capture_bonus`: 2.369 (aggressive capturing strategy)
- `throw_again_bonus`: 2.182 (prioritize extra turns)
- `winning_bonus`: 1489.6 (strong endgame focus)
- `shortcut_bonus`: 0.649 (utilize board shortcuts)

The optimization process automatically finds optimal weights for:
- `distance_weight`: Importance of distance-to-goal heuristic
- `danger_weight`: Weight for capture threat analysis  
- `throw_again_bonus`: Bonus for extra turn opportunities
- `capture_bonus`: Reward for capturing opponent pieces
- `finishing_bonus`: Bonus for completing pieces
- `winning_bonus`: Large bonus for winning the game
- `early_game_modifier`: Early game strategy adjustment
- `shortcut_bonus`: Incentive for using shortcuts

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

