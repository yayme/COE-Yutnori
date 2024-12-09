import numpy as np
import scipy.stats

import yut.engine
import yut.rule
import example_player

Infinity = 100
distance_to_goal = np.zeros(yut.rule.FINISHED + 1)
outcomes, probs = yut.rule.enumerate_all_cast_outcomes(depth=5)
proba = yut.rule._prob_yutscores

# Precompute the distance to the goal for each position
for _ in range(10):
    for s in range(yut.rule.FINISHED - 1, -1, -1):
        weighted_sum = 0.0
        for outcome, prob in zip(outcomes, probs):
            pos = s
            for ys in outcome:
                pos = yut.rule.next_position(pos, ys, True)
            weighted_sum += (1 + distance_to_goal[pos]) * prob
        distance_to_goal[s] = weighted_sum


def evaluate_score(my_positions, enemy_positions, throw_again):
    my_duplicates = [sum(np == p for np in my_positions) for p in my_positions]
    enemy_duplicates = [sum(np == p for np in enemy_positions) for p in enemy_positions]
    multipliers = [1, 1, 0.7, 0.4, 0.3]

    return -sum(distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p, np in zip(my_positions, my_duplicates)) \
           + sum(distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p, np in
                 zip(enemy_positions, enemy_duplicates)) \
           + (+1 if throw_again else 0)


dict = {}
maxdepth = 1
Infinity = 2000


class bot(yut.engine.Player):
    def name(self):
        return "bot"

    def __init__(self):
        super().__init__()
        self.transposition_table = {}  # Cache for evaluated states

    def hash_state(self, my_positions, enemy_positions, available_yutscores, throw_again):
        """Create a unique hash for a game state."""
        return (
            tuple(my_positions),
            tuple(enemy_positions),
            tuple(sorted(available_yutscores)),
            throw_again
        )

    def tree(self, maximizer, my_positions, enemy_positions, available_yutscores, throw_again, depth=0, alpha=-2000,
             beta=2000):
        next_maximizer = maximizer

        if not throw_again and len(available_yutscores) == 1:
            next_maximizer += 1  # Switch to the next player if no extra turn

        # Check for terminal states or depth limit
        if all(num == 30 for num in my_positions):
            return 120 if maximizer % 2 == 0 else -120
        if depth == maxdepth:
            result = evaluate_score(my_positions, enemy_positions, throw_again)
            return result if maximizer % 2 == 0 else -result

        state_hash = self.hash_state(my_positions, enemy_positions, available_yutscores, throw_again)

        # Check cache for previously computed result
        if state_hash in self.transposition_table:
            return self.transposition_table[state_hash] if maximizer % 2 == 0 else -self.transposition_table[state_hash]

        score = -Infinity  # Initialize to the lowest score for maximizer comparison

        # 1. If we have an extra throw, calculate the score based on dice rolls
        if throw_again:
            roll_scores = []

            for i, prob in enumerate(proba):  # Iterate through the dice rolls and probabilities
                yut_score = i + 1
                if yut_score == 6:
                    yut_score = -1  # Adjust yut_score for 'backward move'

                # Make a copy of available_yutscores for this turn (don't modify the original)
                new_available_yutscores = available_yutscores[:]
                new_available_yutscores.append(yut_score)

                roll_score = -Infinity  # Find the best score for the current roll

                for mi, mp in enumerate(my_positions ):
                    if mp == yut.rule.FINISHED:
                        continue

                    for ys in new_available_yutscores:
                        for shortcut in [True, False]:
                            legal_move, next_my_positions, next_enemy_positions, num_mals_caught = yut.rule.make_move(
                                my_positions,
                                enemy_positions,
                                mi, ys, shortcut
                            )
                            if legal_move:
                                # Remove the used yut_score from the list of available scores
                                next_available_yutscores = new_available_yutscores[:]
                                if ys in next_available_yutscores:
                                    next_available_yutscores.remove(ys)

                                # Recursively call the tree function to evaluate the next state
                                child_score = self.tree(
                                    next_maximizer,
                                    next_my_positions if next_maximizer == maximizer else next_enemy_positions,
                                    next_enemy_positions if next_maximizer == maximizer else next_my_positions,
                                    next_available_yutscores,
                                    num_mals_caught > 0,
                                    depth + 1,
                                    alpha,
                                    beta
                                )

                                roll_score = max(roll_score, child_score)  # Find the best score for this roll

                roll_scores.append(roll_score * prob)  # Multiply by probability

            score = sum(roll_scores)  # Sum the weighted scores for all rolls

        # 2. For already known yutscores (non-extra throw), calculate the deterministic score
        else:
            for mi, mp in enumerate(my_positions if maximizer % 2 == 0 else enemy_positions):
                if mp == yut.rule.FINISHED:
                    continue
                for ys in available_yutscores:
                    for shortcut in [True, False]:
                        legal_move, next_my_positions, next_enemy_positions, num_mals_caught = yut.rule.make_move(
                            my_positions, enemy_positions, mi, ys, shortcut
                        )
                        if legal_move:
                            new_yutscores = available_yutscores[:]
                            if ys in new_yutscores:
                                new_yutscores.remove(ys)
                            next_turn = maximizer
                            if len(new_yutscores) != 0 or num_mals_caught > 0:
                                next_turn = maximizer + 1

                            # Call the tree function recursively to evaluate the next state
                            score = self.tree(
                                next_turn, next_my_positions if next_turn == maximizer else next_enemy_positions,
                                next_enemy_positions if next_turn == maximizer else next_my_positions,
                                new_yutscores, num_mals_caught > 0
                            )

                            # Update score with the best action score
                            if score > score:
                                score = score

        # Cache the result before returning
        self.transposition_table[state_hash] = score
        return score

    def action(self, state):
        turn, my_positions, enemy_positions, available_yutscores = state
        bestscore = -Infinity
        mymove = [0, 0, True]

        # Evaluate the best action for regular yutscores
        for mi, mp in enumerate(my_positions):
            if mp == yut.rule.FINISHED:
                continue
            for ys in available_yutscores:
                for shortcut in [True, False]:
                    legal_move, next_my_positions, next_enemy_positions, num_mals_caught = yut.rule.make_move(
                        my_positions, enemy_positions, mi, ys, shortcut
                    )
                    if legal_move:
                        new_yutscores = available_yutscores[:]
                        if ys in new_yutscores:
                            new_yutscores.remove(ys)
                        next_turn = turn
                        if len(new_yutscores) != 0 or num_mals_caught > 0:
                            next_turn = turn + 1

                        score = self.tree(
                            next_turn, next_my_positions if next_turn == turn else next_enemy_positions,
                            next_enemy_positions if next_turn == turn else next_my_positions,
                            new_yutscores, num_mals_caught > 0
                        )

                        if score >= bestscore:
                            bestscore = score
                            mymove = [mi, ys, shortcut]

        return mymove[0], mymove[1], mymove[2], ""

if __name__ == "__main__":
    p = bot()
    opp = example_player.ExamplePlayer()
    engine = yut.engine.GameEngine()
    won = 0
    for s in range(100):
        winner = engine.play(p, opp, seed=s+10000)
        if winner == 0:
            won += 1
            print("Player 1 won!")
        else:
            print("Player 2 won!")
    print(f"won percentage {won}%")
