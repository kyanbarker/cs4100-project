"""
The Big zaddy Barry agent class.
"""
import pygame

class AgentInfo():
    """
    Strips out important fields we get from Game class.
    """
    def __init__(self, game) -> None:
        self.score:int = game.score
        self.player_pos_y:int = game.player_pos_y
        
        self.player_vel_x:int = game.player_vel_x
        self.player_vel_y:int = game.player_vel_y
        
        self.is_moving_up:bool = game.is_moving_up
        
        self.obstacles_list:list[list] = game.obstacles_list

class BigBarry():
    def __init__(self) -> None:
        self.weights = {}
        
    def getWeights(self):
        return self.weights

    def getQValue(self, state, action):
        """
          Should return Q(state,action) = w * featureVector
          where * is the dotProduct operator
        """
        return self.weights * self.featExtractor.getFeatures(state, action)
    
    def update(self, state, action, nextState, reward):
        """
           Should update your weights based on transition
        """
        features = self.featExtractor.getFeatures(state, action)
        diff = ((reward + self.discount * self.computeValueFromQValues(nextState)) - self.weights *
                features)
        for feature, value in features.items():
            self.weights[feature] += self.alpha * diff * value
            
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
        bestActions = [action for q, action in qValues if q ==bestValue]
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
        if util.flipCoin(self.epsilon):
            action = random.choice(legalActions)
        else:
            action = self.computeActionFromQValues(state)

        return action
    
    # Just returns an 'up' action rn        
    def get_action(self, info: AgentInfo) -> pygame.event.Event:
        up_type = pygame.KEYDOWN  # event id
        up_event = pygame.event.Event(up_type, {'unicode': 'w', 'key': 119, 'mod': 0, 'scancode': 26, 'window': None})  # event object
        print("Jesse up event: ", up_event)
        
        return up_event