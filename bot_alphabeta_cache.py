import numpy as np
import scipy.stats


import yut.engine
import yut.rule
import example_player

distance_to_goal = np.zeros(yut.rule.FINISHED + 1)
outcomes, probs = yut.rule.enumerate_all_cast_outcomes(depth=5)
proba = yut.rule._prob_yutscores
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

    return - sum(distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p, np in zip(my_positions, my_duplicates)) \
        + sum(distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p, np in
              zip(enemy_positions, enemy_duplicates)) \
        + (+1 if throw_again else 0)


dict = {}
maxdepth = 0
Infinity = 100


from functools import lru_cache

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

    def tree(self, maximizer, my_positions, enemy_positions, available_yutscores, throw_again, depth=0, alpha=-100, beta=100):
        # Determine the next player
        next_maximizer = maximizer


        if not throw_again:
            next_maximizer += 1  # Switch to the next player if no extra turn

        # Check for terminal states or depth limit
        if all(num == yut.rule.FINISHED for num in my_positions):  # All pieces finished
            return 10 if maximizer % 2 == 0 else -10
        if depth == maxdepth:  # Depth limit reached
            result = evaluate_score(my_positions, enemy_positions, throw_again)
            return result if maximizer % 2 == 0 else -result

        # Check if state already evaluated
        state_hash = self.hash_state(my_positions, enemy_positions, available_yutscores, throw_again)
        if state_hash in self.transposition_table:
            result= self.transposition_table[state_hash]
            return result if maximizer % 2 == 0 else -result

        # Initialize score based on player type
        score = -Infinity if maximizer % 2 == 0 else Infinity

        # Iterate through dice rolls
        for i in range(6):
            yut_score = i + 1
            if yut_score == 6:
                yut_score = -1  # Adjust yut_score for 'backward move'

            new_available_yutscores = available_yutscores[:]
            new_available_yutscores.append(yut_score)

            for mi, mp in enumerate(my_positions):
                if mp == yut.rule.FINISHED:
                    continue

                for ys in new_available_yutscores:
                    for shortcut in [True, False]:
                        legal_move, next_my_positions, next_enemy_positions, num_mals_caught = yut.rule.make_move(
                            my_positions ,
                            enemy_positions ,
                            mi, ys, shortcut
                        )
                        if legal_move:
                            # Update available yut scores
                            next_available_yutscores = new_available_yutscores[:]
                            if ys in next_available_yutscores:
                                next_available_yutscores.remove(ys)

                            # Evaluate child state
                            child_score = self.tree(
                                next_maximizer,
                                next_my_positions if next_maximizer%2==maximizer%2 else next_enemy_positions,
                                next_enemy_positions if next_maximizer % 2 == maximizer%2 else next_my_positions,
                                next_available_yutscores,
                                num_mals_caught > 0,
                                depth + 1,
                                alpha,
                                beta
                            )

                            if maximizer % 2 == 0:  # Maximizing player
                                score = max(score, child_score)
                                alpha = max(alpha, score)
                            else:  # Minimizing player
                                score = min(score, child_score)
                                beta = min(beta, score)

                            # Alpha-beta pruning
                            if beta <= alpha:
                                break

        # Cache the result before returning
        self.transposition_table[state_hash] = score
        return score

    def action(self, state):
        turn, my_positions, enemy_positions, available_yutscores = state
        bestscore = -Infinity
        mymove = [0, 0, True]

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
                        next_turn=turn
                        if ys in new_yutscores:
                            new_yutscores.remove(ys)
                        if len(new_yutscores)==0 or num_mals_caught==0:
                            next_turn+=1






                        score = -self.tree(
                            next_turn, next_my_positions, next_enemy_positions,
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
        winner = engine.play(p, opp, seed=s)
        if winner == 0:
            won += 1
            print("Player 1 won!")
        else:
            print("Player 2 won!")
    print(f"won percentage {won }%")

