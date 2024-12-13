import numpy as np
import random
from scipy.optimize import minimize
import yut.engine
import example_player
import sandbox2

# Initialize distance-to-goal heuristic
distance_to_goal = np.zeros(yut.rule.FINISHED + 1)
outcomes, probs = yut.rule.enumerate_all_cast_outcomes(depth=5)
proba = yut.rule._prob_yutscores

# Precompute distance to goal for heuristic optimization
for _ in range(10):
    for s in range(yut.rule.FINISHED - 1, -1, -1):
        weighted_sum = 0.0
        for outcome, prob in zip(outcomes, probs):
            pos = s
            for ys in outcome:
                pos = yut.rule.next_position(pos, ys, True)
            weighted_sum += (1 + distance_to_goal[pos]) * prob
        distance_to_goal[s] = weighted_sum

class ExamplePlayer(yut.engine.Player):
    def __init__(self, params):
        self.params = params  # Heuristic coefficients

    def name(self):
        return "Example"

    def evaluate_score(self, my_positions, enemy_positions, throw_again):
        my_duplicates = [sum(np == p for np in my_positions) for p in my_positions]
        enemy_duplicates = [sum(np == p for np in enemy_positions) for p in enemy_positions]
        multipliers = self.params[:5]  # Multipliers for duplicates
        danger_weight = self.params[5]  # Weight for danger heuristic
        throw_again_bonus = self.params[6]  # Bonus for throw_again

        # Compute danger heuristic
        danger = 0
        for i, j in zip(my_positions, enemy_positions):
            if abs(i - j) > 5:
                continue
            danger += (j - i) * proba[abs(i - j) - 1]

        sm = sum(my_duplicates) / 2

        # Calculate score using the heuristic coefficients
        ans = (
            -sum(
                distance_to_goal[p] * (multipliers[np] if p != 0 else 1)
                for p, np in zip(my_positions, my_duplicates)
            )
            + sum(
                distance_to_goal[p] * (multipliers[np] if p != 0 else 1)
                for p, np in zip(enemy_positions, enemy_duplicates)
            )
            + (throw_again_bonus if throw_again else 0)
            + danger_weight * danger
            + sm / 10
        )
        return ans

    def action2(self, state, depth=0):
        turn, my_positions, enemy_positions, available_yutscores = state
        scores = []

        for mi, mp in enumerate(my_positions):
            cnt = 0
            if mp == yut.rule.FINISHED:
                cnt += 1
                continue
            for ys in available_yutscores:
                for shortcut in [True, False]:
                    legal_move, next_my_positions, next_enemy_positions, num_mals_caught = yut.rule.make_move(
                        my_positions, enemy_positions, mi, ys, shortcut
                    )

                    if legal_move:
                        extra = 0
                        d = distance_to_goal[mp]
                        if d < 10:
                            extra += 1 - d / 30
                        else:
                            extra -= d / 30

                        if shortcut:
                            extra += 0.5

                        if num_mals_caught > 0:
                            extra += num_mals_caught

                        if distance_to_goal[mi] <= ys:
                            if cnt == 3:
                                extra += 1000

                            extra += cnt + 1

                        cur_score = extra + self.evaluate_score(
                            next_my_positions, next_enemy_positions, num_mals_caught > 0
                        )
                        scores.append((cur_score, mi, ys, shortcut))

        if not scores:
            scores.append((-float("inf"), 0, 0, False))

        scores.sort(reverse=True)
        return scores[0]

    def action(self, state):
        score = self.action2(state)
        _, b, c, d = score
        return b, c, d, ""

    def on_my_action(self, state, my_action, result):
        pass

    def on_enemy_action(self, state, enemy_action, result):
        pass

# Optimization setup
def evaluate_heuristics(params):
    player = ExamplePlayer(params)
    opponent = sandbox2.ExamplePlayer()
    engine = yut.engine.GameEngine()

    wins = 0
    for seed in range(20):  # Play 20 games per evaluation
        winner = engine.play(player, opponent, seed=seed)
        if winner == 0:
            wins += 1

    return -wins  # Minimize negative win rate

if __name__ == "__main__":
    initial_params = [1.0, 1.0, 0.7, 0.4, 0.3, 1.0, 1.0]  # Initial heuristic coefficients

    result = minimize(
        evaluate_heuristics,
        initial_params,
        method="Nelder-Mead",
        options={"maxiter": 50, "disp": True},
    )

    optimized_params = result.x
    print("Optimized parameters:", optimized_params)

    # Test optimized parameters
    player = ExamplePlayer(optimized_params)
    opponent = sandbox2.ExamplePlayer()
    opp=example_player.ExamplePlayer()
    engine = yut.engine.GameEngine()

    wins = 0
    for seed in range(100):
        winner = engine.play(player, opp, seed=seed)
        if winner == 0:
            wins += 1

    print(f"Win rate with optimized parameters: {wins}%")
