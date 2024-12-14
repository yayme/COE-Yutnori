import numpy as np
import scipy.stats
import yut.engine
import example_player
from CoE202_final.final.sandbox1 import distance_to_goal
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
def evaluate_score( my_positions, enemy_positions, throw_again ):
    my_duplicates = [ sum(np == p for np in my_positions) for p in my_positions ]
    enemy_duplicates = [ sum(np == p for np in enemy_positions) for p in enemy_positions ]
    multipliers = [ 1, 1, 0.7, 0.4, 0.3 ]
    danger=Danger(my_positions,enemy_positions, throw_again)
    shortcut=0
    for pos in my_positions:
        if pos in [5,10,15]:
            shortcut+=1

    return - sum( distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p,np in zip(my_positions,my_duplicates) ) \
            + sum( distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p,np in zip(enemy_positions,enemy_duplicates) ) \
            + ( +1 if throw_again else 0 )+danger+shortcut/30

def Danger(my_positions, enemy_positions, throw_again):
    result=0
    for (i,j) in zip(my_positions,enemy_positions):
        if abs(i-j)>5:
            continue
        result+=(j-i)*proba[abs(i-j)-1]





    return result

class MyAlgo(yut.engine.Player):
    def name(self):
        return "MyAlgo"

    def action(self, state):
        turn, my_positions, enemy_positions, available_yutscores = state

        scores = []
        cnt=0
        cnt_opp=0
        for my in my_positions:
            if my==30:
                cnt+=1
        for pos in enemy_positions:
            if pos==30:
                cnt_opp+=1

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
                        if mp==0 and turn<=6 :
                            ds=-ds
                        extra+=ds/30
                        if shortcut:
                            extra+=0
                        #     always take shortcuts
                        if num_mals_caught>0:
                            extra+=num_mals_caught
                            if cnt_opp==3:
                                extra+=100
                        if next_my_positions[mi]==30:
                            if cnt==3:
                                extra+=100
                            extra+=1

                        scores.append( (extra+evaluate_score(next_my_positions, next_enemy_positions, num_mals_caught>0), mi, ys, shortcut ) )
        scores.sort(reverse=True)
        lim=0
        rn=0
        # while lim<len(scores) and scores[0][0]-scores[lim][0]<=1:
        #     lim+=1
        # lim=min(lim,1)
        #
        # rn=random.randint(0,lim-1)
        # if turn>=6:
        #     rn=0

        return scores[rn][1], scores[rn][2], scores[rn][3], ""


if __name__ == "__main__":
    p = MyAlgo()
    opp=example_player.ExamplePlayer()
    engine = yut.engine.GameEngine()
    won=0
    for s in range(100):
        winner = engine.play( opp, p, seed=s+10)
        if winner == 0:
            won+=1
            print( "Player 1 won!" )
        else:
            print( "Player 2 won!" )
    print(f"{won}%")

