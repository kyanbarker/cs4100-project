"""
The Big zaddy Barry agent class.
"""
import math
import random

from scripts.settings import MAX_HEIGHT, MIN_HEIGHT, WIDTH
from scripts.tools import flipCoin

class AgentInfo():
    """
    Strips out important fields we get from Game class.
    """
    def __init__(self, game) -> None:
        self.score:int = game.score 
        self.player_pos_y:int = game.player_pos_y
        self.player_pos_x:int = game.player_pos_x
        
        self.player_vel_x:int = game.player_vel_x
        self.player_vel_y:int = game.player_vel_y
        
        self.is_moving_up:bool = game.is_moving_up
        
        self.obstacles_list:list[list] = game.obstacles_list

class BigBarry():
    def __init__(self) -> None:
        self.weights = {
            "player_pos_y": 1,
            "player_vel_x": 1,
            "player_vel_y": 1,
            "dx_to_next_zap": 1,
            "dy_to_next_zap": 1,
            "dx_to_other_zap": 1,
            "dy_to_other_zap": 1,
            "d_to_ceiling": 1,
            "d_to_floor": 1,
        }
        
        self.alpha = 0.002 # learning rate
        self.epsilon = 0.05 # exploration rate
        self.discount = 0.9 # must be < 1 or Q-values grow without bound
        
    def barryFeetExtractor(self, state: AgentInfo, action: bool) -> dict[str, int]: 
        px = state.player_pos_x
        py = state.player_pos_y
        
        obstacle_distances = []
        for ob in state.obstacles_list:
            ob_x_pos = ob[0][0]
            ob_y_pos = ob[0][1]
            # grab all (x, y) positions for obstacles in front of player
            if px < ob_x_pos:
                # only should be around max 2 obstacles in front of player
                if len(obstacle_distances) < 2:
                    obstacle_distances += [(ob_x_pos, ob_y_pos)]

        # pad obstacle_distances if less than 2 obstacles in front of player
        while len(obstacle_distances) < 2:
            obstacle_distances += [(0, 0)]
        
        dist_x_to_next_zap = obstacle_distances[0][0] - px
        dist_y_to_next_zap = obstacle_distances[0][1] - py
        dist_x_to_other_zap = obstacle_distances[1][0] - px
        dist_y_to_other_zap = obstacle_distances[1][1] - py
        
        dist_to_ceiling = MAX_HEIGHT - py
        dist_to_floor = MIN_HEIGHT - py
        
        def sigmoid(x):
            return 1 / (1 + math.exp(-x))
        reduction_factor = WIDTH # scale pixel values to ~[-1, 1] so weights don't diverge

        features = {
            "player_pos_y": state.player_pos_y / reduction_factor,
            "player_vel_x": state.player_vel_x / reduction_factor,
            "player_vel_y": state.player_vel_y / reduction_factor,
            "dx_to_next_zap": dist_x_to_next_zap / reduction_factor,
            "dy_to_next_zap": dist_y_to_next_zap / reduction_factor,
            "dx_to_other_zap": dist_x_to_other_zap / reduction_factor,
            "dy_to_other_zap": dist_y_to_other_zap / reduction_factor,
            "d_to_ceiling": sigmoid(dist_to_ceiling),
            "d_to_floor": sigmoid(dist_to_floor)
        }
        
        return features
    
    def getLegalActions(self, state):
        # always can go up or down
        return [True, False]
        
    def getWeights(self):
        return self.weights

    def getQValue(self, state: AgentInfo, action):
        """
          Should return Q(state,action) = w * featureVector
          where * is the dotProduct operator
        """
        features = self.barryFeetExtractor(state, action)
        return sum(self.weights[feature] * value for feature, value in features.items())
    
    def update(self, state, action, nextState, reward):
        """
           Should update your weights based on transition
        """
        features = self.barryFeetExtractor(state, action)
        difference = (reward + self.discount * self.computeValueFromQValues(nextState)) - self.getQValue(state, action)
        for feature, prev_weight in features.items():
            self.weights[feature] += self.alpha * difference * prev_weight 
            
    def computeValueFromQValues(self, state):
        """
          Returns max_action Q(state,action)
          where the max is over legal actions.  Note that if
          there are no legal actions, which is the case at the
          terminal state, you should return a value of 0.0.
        """
        legalActions = self.getLegalActions(state)
        if not legalActions:
            return 0
        return max(self.getQValue(state, action) for action in legalActions)

    def computeActionFromQValues(self, state):
        """
          Compute the best action to take in a state.  Note that if there
          are no legal actions, which is the case at the terminal state,
          you should return None.
        """
        legalActions = self.getLegalActions(state)
        if not legalActions:
            return None
        qValues = [(self.getQValue(state, action), action) for action in legalActions]
        bestValue = max(q for q, _ in qValues)
        print("Best val: ", bestValue)
        bestActions = [action for q, action in qValues if q == bestValue]
        return random.choice(bestActions)
    
    def getAction(self, state):
        """
          Compute the action to take in the current state.  With
          probability self.epsilon, we should take a random action and
          take the best policy action otherwise.  Note that if there are
          no legal actions, which is the case at the terminal state, you
          should choose None as the action.

          HINT: You might want to use util.flipCoin(prob)
          HINT: To pick randomly from a list, use random.choice(list)
        """
        # Pick Action
        legalActions = self.getLegalActions(state)
        action = None
        if not legalActions:
            return None
        if flipCoin(self.epsilon):
            action = random.choice(legalActions)
        else:
            action = self.computeActionFromQValues(state)

        return action