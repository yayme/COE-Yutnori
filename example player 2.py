import numpy as np
import scipy.stats
import yut.engine
import example_player
import random
import sandbox2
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

def evaluate_score( my_positions, enemy_positions, throw_again ):
    my_duplicates = [ sum(np == p for np in my_positions) for p in my_positions ]
    enemy_duplicates = [ sum(np == p for np in enemy_positions) for p in enemy_positions ]
    multipliers = [ 1, 1, 0.7, 0.4, 0.3 ]
    multipliers=[num*1 for num in multipliers]
    danger=Danger(my_positions,enemy_positions, throw_again)

    ans=- sum( distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p,np in zip(my_positions,my_duplicates) ) \
            + sum( distance_to_goal[p] * (multipliers[np] if p != 0 else 1) for p,np in zip(enemy_positions,enemy_duplicates) ) \
            + ( +1 if throw_again else 0 )+danger
    # print(ans)
    return ans

def Danger(my_positions, enemy_positions, throw_again):
    result=0
    for (i,j) in zip(my_positions,enemy_positions):
        if abs(i-j)>5:
            continue
        result+=(j-i)*proba[abs(i-j)-1]
    if throw_again:
        if result>=0:
            result*=2
        else:
            result/=2


    return result

maxdepth=0
class ExamplePlayer(yut.engine.Player):
    def name(self):
        return "Example"

    def action2(self, state, depth=0):
        turn, my_positions, enemy_positions, available_yutscores = state
        scores = []
        for mi, mp in enumerate(my_positions):
            cnt=0
            if mp == yut.rule.FINISHED:
                cnt+=1
                continue
            for ys in available_yutscores:
                for shortcut in [True, False]:
                    legal_move, next_my_positions, next_enemy_positions, num_mals_caught = yut.rule.make_move(
                        my_positions, enemy_positions, mi, ys, shortcut
                    )

                    if legal_move:
                        extra = 0
                        if shortcut:
                            extra += 0.5
                        #     always take shortcuts
                        if num_mals_caught > 0:
                            extra += num_mals_caught
                        if distance_to_goal[mi] <= ys:
                            if cnt==3:
                                extra+=1000

                            extra += cnt+1
                        cur_score=extra + evaluate_score(next_my_positions, next_enemy_positions,num_mals_caught > 0)
                        if depth == maxdepth:
                            scores.append((cur_score,mi,ys,shortcut))


                        else:
                            new_available_yutscores = available_yutscores[:]
                            if ys in new_available_yutscores:
                                new_available_yutscores.remove(ys)
                            new_turn = turn
                            if num_mals_caught > 0:
                                new_available_yutscores.append(random.randint(1,5))
                            if len(new_available_yutscores) > 0:
                                new_turn = turn + 1
                            else:
                                new_available_yutscores.append(random.randint(1,5))
                            new_my_positions = next_enemy_positions
                            new_enemy_positions = next_my_positions
                            if new_turn == turn:
                                new_my_positions = next_my_positions
                                new_enemy_positions = next_enemy_positions

                            new_state = (new_turn, new_my_positions, new_enemy_positions, new_available_yutscores)

                            new_score, b, c, d = self.action2(new_state, depth + 1)
                            if new_turn==turn:
                                scores.append((cur_score+0.1*new_score, mi, ys, shortcut))
                            else:
                                scores.append((cur_score-0.1*new_score, mi, ys, shortcut))

        # Fallback in case no moves are valid
        if not scores:
            scores.append((-float('inf'), 0, 0, False))

        scores.sort(reverse=True)
        l=min(1,len(scores))
        rn=random.randint(0,l-1)
        return scores[rn]


    def action(self,state):
        score=self.action2(state)

        a,b,c,d=score

        return b,c,d,""

    def on_my_action(self, state, my_action, result):

        pass

    def on_enemy_action(self, state, enemy_action, result):
        pass




if __name__ == "__main__":
    p = ExamplePlayer()
    opp=example_player.ExamplePlayer()
    opp2=sandbox2.ExamplePlayer()

    engine = yut.engine.GameEngine()
    won=0

    for s in range(100):
        winner = engine.play( p, opp, seed=s )
        if winner == 0:
            won+=1
            print( "Player 1 won!" )
        else:
            print( "Player 2 won!" )
    print(f"{won}%")
    won=0



