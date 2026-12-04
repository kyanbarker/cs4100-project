"""
The place to train the big brawny Barry.
"""
import pygame

import scripts.settings as settings
from scripts.barry_agent import AgentInfo, BigBarry
import scripts.menu as menu
import scripts.game as game

class BarryTraining():
    def __init__(self, agent: BigBarry):
        pygame.init()
        self.screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
        pygame.display.set_caption(settings.TITLE)
        pygame.display.set_icon(pygame.image.load(settings.ICON_LOC))
        self.clock = pygame.time.Clock()
        self.dt = None

        # audio
        self.global_volume = 0.56
        self.music_volume = 0.48
        self.sfx_volume = 1
        self.last_global_volume = self.global_volume
        self.last_music_volume = self.music_volume
        self.sound_on = True
        self.music_on = True

        self.coins = 0
        self.player_skin = 'Peter'
        self.skins_purchased = ['Peter']

        # game states TODO maybe change to stack list
        self.running = True  # running the program
        self.playing = False
        self.in_menu = True
        self.game = None
        self.menu = menu.Menu(self)

        self.already_instantiated_game = False
        
        ####################### BARRY AGENT #####################
        self.is_training = True # will be true here

        # False = don't draw anything during training (~80x faster). Eval always renders.
        self.render_training = False
        self.render = True  # read by Game.update_game each frame; set per episode in run_episode
        self.real_screen = self.screen
        self.null_screen = pygame.Surface((1, 1))  # blits onto this get clipped, so drawing is nearly free

        self.training_frame_rate = 100
        self.training_loops = 200
        self.agent = agent

        # per-episode multiplicative decay and floors (evaluate_barry.py overrides these)
        self.epsilon_decay = 0.998
        self.epsilon_min = 0.01
        self.alpha_decay = 0.999
        self.alpha_min = 0.0005

    def main_loop(self):
        while self.in_menu:
            self.update_dt()
            self.menu.update_menu(self, is_training=self.is_training)

        # training phase
        for episode in range(1, self.training_loops + 1):
            score = self.run_episode()
            print(f"Episode {episode}/{self.training_loops} | score: {score:.0f} | eps: {self.agent.epsilon:.3f} | alpha: {self.agent.alpha:.5f}")
            
            # decay exploration and learning rate over time
            self.agent.epsilon = max(self.epsilon_min, self.agent.epsilon * self.epsilon_decay)
            self.agent.alpha = max(self.alpha_min, self.agent.alpha * self.alpha_decay)

        # watch the trained model
        print("Training done --")
        print(f"Final Barry Weights: {self.agent.getWeights()}")
        print("Watching Barry at normal speed...")
        self.is_training = False
        self.agent.epsilon = 0
        self.agent.alpha = 0
        episode = 0
        while self.running:
            episode += 1
            score = self.run_episode(is_evaluating=True)
            print(f"Eval episode {episode} | score: {score:.0f}")

    def run_episode(self, is_evaluating=False):
        """Play one game with Barry until he dies, then return the score."""
        pygame.event.clear()  # drop leftover DIED events from the last episode so Barry doesn't instantly die
        # the game blits straight onto self.screen, so point it at a 1x1 surface when not rendering
        self.render = is_evaluating or self.render_training
        self.screen = self.real_screen if self.render else self.null_screen
        self.game = game.Game(self)
        self.playing = True
        done = False
        while not done:
            # frame skip: pick one action, hold it for FRAME_SKIP frames, then do one Q-update.
            # deciding every single frame doesn't work: one frame of thrust barely moves Barry,
            # so Q(s, up) and Q(s, down) end up nearly equal and nothing gets learned.
            state = AgentInfo(self.game)
            action = self.agent.getAction(state, is_evaluating)
            total_reward = 0
            for _ in range(settings.FRAME_SKIP):
                self.update_dt()
                # always let the agent drive (is_training=True for the Game means "agent controls Barry")
                done = self.game.update_game(self, action, is_training=True)
                if done:
                    # Reward for dying was too low lol, was -100 but the agent would hold 'up'
                    # to get score of 300 then die every time.
                    total_reward += -700
                    break
                total_reward += 1

            if not is_evaluating:
                self.agent.update(state=state, action=action, nextState=AgentInfo(self.game),
                                  reward=total_reward, done=done)
        return self.game.score

    def update_dt(self):
        # Fixed timestep: every frame simulates exactly AGENT_DT seconds in both modes,
        # so the physics Barry trains on are identical to the physics he's evaluated on.
        if self.is_training:
            self.clock.tick()  # no cap -> run as fast as the CPU allows
        else:
            self.clock.tick(settings.AGENT_FPS)  # cap to real time so it's watchable
        self.dt = settings.AGENT_DT
