"""
The Big zaddy Barry agent class.
"""
import random

import pygame

from scripts.settings import AGENT_DT, FRAME_SKIP, GRAVITY, MAX_HEIGHT, MIN_HEIGHT, WIDTH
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
        
        # copy the rects: the game moves obstacles in place, which would silently change this saved state
        self.obstacles_list:list[list] = [[ob[0].copy(), ob[1]] for ob in game.obstacles_list]
        self.player_height:int = game.player_rect.height
        self.player_width:int = game.player_rect.width

        # same y values the game clamps barry to in Game.move_things
        self.floor_y:int = MIN_HEIGHT - game.player_surface.get_size()[0]
        self.ceiling_y:int = MAX_HEIGHT

class BigBarry():
    def __init__(self) -> None:
        # ONE set of weights shared by both actions. The features themselves depend on the action
        # (we simulate where barry ends up if he holds it), like the Pacman feature extractor.
        # Before, both actions saw the exact same features with separate weights, so the difference
        # Q(up) - Q(down) was basically just the difference in bias weights -> greedy barry picked the
        # same action every single frame during eval and never moved.
        self.weights = {
            "bias": 0,
            "hits_zap": 0,
            "trapped": 0,
            "danger_after": 0,
            "on_floor_after": 0,
            "on_ceiling_after": 0,
        }
        
        self.alpha = 0.01 # learning rate
        self.epsilon = 0.5 # exploration rate (decayed each episode in barry_training)
        self.discount = 0.99 # per decision (one decision = FRAME_SKIP frames); must be < 1 or Q-values grow without bound

    @staticmethod
    def simulate(state: AgentInfo, y: float, vel_y: float, shift: float, action: bool, frames: int):
        """
        Replays Game.move_things' vertical physics for `frames` frames while holding `action`.
        `shift` = how far zappers have already scrolled left (pixels) from where they are in `state`.
        Returns (y, vel_y, shift, hit) where hit is True if barry touches a zapper on the way.
        """
        dt = AGENT_DT
        accel = GRAVITY * dt * state.player_vel_x * 1.8
        scroll = state.player_vel_x * dt * 1.1
        hit = False
        for _ in range(frames):
            shift += scroll
            vel_y += -accel if action else accel
            if y < state.ceiling_y:
                y, vel_y = state.ceiling_y, 0
            elif y > state.floor_y:
                y, vel_y = state.floor_y, 0
            else:
                y += vel_y * dt
            if not hit:
                barry = pygame.Rect(state.player_pos_x, int(y), state.player_width, state.player_height)
                for ob in state.obstacles_list:
                    r = ob[0]
                    hitbox = pygame.Rect(int(r.x - shift) + 25, r.y + 18, r.width - 50, r.height - 36)
                    if hitbox.colliderect(barry):
                        hit = True
                        break
        return y, vel_y, shift, hit

    def barryFeetExtractor(self, state: AgentInfo, action: bool) -> dict[str, float]:
        # where is barry after holding this action for one decision (FRAME_SKIP frames)?
        y, vel_y, shift, hits_zap = self.simulate(state, state.player_pos_y, state.player_vel_y, 0, action, FRAME_SKIP)

        # after that, can barry still escape? try holding up or down for the next few decisions
        trapped = 0
        if not hits_zap:
            escapes = [not self.simulate(state, y, vel_y, shift, a, FRAME_SKIP * 6)[3] for a in (True, False)]
            trapped = 0 if any(escapes) else 1

        danger = self.dangerAt(state, y, shift)

        return {
            "bias": 1,
            "hits_zap": 1 if hits_zap else 0,
            "trapped": trapped,
            "danger_after": danger,
            "on_floor_after": 1 if y >= state.floor_y else 0,
            "on_ceiling_after": 1 if y <= state.ceiling_y else 0,
        }

    def dangerAt(self, state: AgentInfo, y: float, shift: float) -> float:
        """
        0 if barry (at height y) isn't lined up with the next zapper, otherwise goes from 0
        (a screen away) to 1 (touching). Uses the same shrunk hitbox as Game.obstacles_check_collision.
        """
        barry_top = y
        barry_bottom = y + state.player_height
        barry_right = state.player_pos_x + state.player_width
        danger = 0
        for ob in state.obstacles_list:
            r = ob[0]
            if r.right - shift <= state.player_pos_x:
                continue  # already passed
            hit_top = r.y + 18
            hit_bottom = r.bottom - 18
            lined_up = barry_bottom > hit_top and barry_top < hit_bottom
            dx = (r.x - shift + 25) - barry_right
            closeness = max(0, min(1, 1 - dx / WIDTH))
            danger = max(danger, closeness if lined_up else 0)
        return danger
    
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
    
    def update(self, state, action, nextState, reward, done:bool):
        """
           Should update your weights based on transition
        """
        features = self.barryFeetExtractor(state, action)
        if not done:
            difference = (reward + self.discount * self.computeValueFromQValues(nextState)) - self.getQValue(state, action)
        else:
            # barry died, so there is no future value to add
            difference = reward - self.getQValue(state, action)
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
        bestActions = [action for q, action in qValues if q == bestValue]
        return random.choice(bestActions)
    
    def getAction(self, state, is_evaluating: bool=False):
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
        
        if is_evaluating:
            action = self.computeActionFromQValues(state)
        elif flipCoin(self.epsilon): # choose with epsilon probability
            # no need to hold random actions here: barry_training already holds every action for FRAME_SKIP frames
            action = random.choice(legalActions)
        else:
            action = self.computeActionFromQValues(state)

        return action