import numpy as np
import scipy.stats
import yut.engine
import yut.rule
import example_player
import random

distance_to_goal = np.zeros( yut.rule.FINISHED+1 )
outcomes, probs = yut.rule.enumerate_all_cast_outcomes(depth=5)
proba=yut.rule._prob_yutscores
for _ in range(10):
    for s in range( yut.rule.FINISHED-1, -1, -1):
        weighted_sum = 0.0
        for outcome, prob in zip( outcomes, probs ):
            pos = s
            for ys in outcome:
                pos = yut.rule.next_position( pos, ys, True )
            weighted_sum += ( 1 + distance_to_goal[pos] ) * prob
        distance_to_goal[s] = weighted_sum

def distance(pos):
    return (30-pos)
def evaluate_score( my_positions, enemy_positions, throw_again, weights=None ):
    if weights is None:
        weights = {'danger_weight': 1.0}
    
    my_duplicates = [ sum(np == p for np in my_positions) for p in my_positions ]
    enemy_duplicates = [ sum(np == p for np in enemy_positions) for p in enemy_positions ]
    multipliers = [ 1, 1, 0.7, 0.4, 0.3 ]
    danger = Danger(my_positions, enemy_positions, throw_again) * weights.get('danger_weight', 1.0)

    return - sum( distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p,np in zip(my_positions,my_duplicates) ) \
            + sum( distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p,np in zip(enemy_positions,enemy_duplicates) ) \
            + ( +1 if throw_again else 0 ) + danger

def Danger(my_positions, enemy_positions, throw_again):
    result=0
    for (i,j) in zip(my_positions,enemy_positions):
        if abs(i-j)>5:
            continue
        result+=(j-i)*proba[abs(i-j)-1]

    return result

class ExamplePlayer(yut.engine.Player):
    def __init__(self, weights=None):
        self.weights = weights or {
            'distance_weight': 1.0,
            'danger_weight': 1.0,
            'throw_again_bonus': 1.0,
            'capture_bonus': 1.0,
            'finishing_bonus': 1.0,
            'winning_bonus': 1000.0,
            'early_game_modifier': 1.0,
            'shortcut_bonus': 0.0
        }
    
    def name(self):
        return "Example"

    def action(self, state):
        turn, my_positions, enemy_positions, available_yutscores = state

        scores = []
        cnt=0
        for my in my_positions:
            if my==30:
                cnt+=1
        unborn_opp=0
        for opp in enemy_positions:
            if opp==0:
                unborn_opp+=1

        for mi, mp in enumerate(my_positions):
            if mp == yut.rule.FINISHED:
                continue

            for ys in available_yutscores:
                for shortcut in [True, False]:
                    legal_move, next_my_positions, next_enemy_positions, num_mals_caught = yut.rule.make_move( my_positions, enemy_positions, mi, ys, shortcut )
                    if legal_move:
                        extra=0
                        ds=distance_to_goal[mp]
                        if mp==0 and turn<=6:
                            ds=-ds * self.weights['early_game_modifier']
                        extra+=ds/30
                        if shortcut:
                            extra += self.weights['shortcut_bonus']
                        if num_mals_caught>0:
                            extra += num_mals_caught * self.weights['capture_bonus']
                        if next_my_positions[mi]==30:
                            if cnt==3:
                                extra += self.weights['winning_bonus']
                            extra += self.weights['finishing_bonus']

                        base_score = evaluate_score(next_my_positions, next_enemy_positions, num_mals_caught>0, self.weights)
                        weighted_score = (
                            base_score * self.weights['distance_weight'] +
                            (1 if num_mals_caught>0 else 0) * self.weights['throw_again_bonus']
                        )
                        
                        scores.append( (extra + weighted_score, mi, ys, shortcut ) )
        scores.sort(reverse=True)
        lim=0
        rn=0

        return scores[rn][1], scores[rn][2], scores[rn][3], ""


if __name__ == "__main__":
    p = ExamplePlayer()
    opp=example_player.ExamplePlayer()
    engine = yut.engine.GameEngine()
    won=0
    for s in range(100):
        winner = engine.play( p, opp, seed=s+1000)
        if winner == 0:
            won+=1
            print( "Player 1 won!" )
        else:
            print( "Player 2 won!" )
    print(f"{won/100}%")

