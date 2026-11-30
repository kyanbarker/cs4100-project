"""
The place to train the big brawny Barry.
"""
import pygame

import scripts.settings as settings
from scripts.barry_agent import AgentInfo, BigBarry
import scripts.menu as menu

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
        self.agent_info = None
        self.training_frame_rate = 500
        self.training_loops = 1000
        self.agent = agent
        
    def main_loop(self):
        while self.in_menu:
            self.update_dt()
            self.menu.update_menu(self, is_training=self.is_training)
        
        for _ in range(self.training_loops):
            while self.playing:  # gameplay loop
                self.update_dt()
                self.agent_info = AgentInfo(self.game)
                self.game.update_game(self, self.agent, self.agent_info, self.is_training)
                print("Barry training weights: ", self.agent.getWeights())

    def update_dt(self):
        self.dt = self.clock.tick(settings.FPS) / self.training_frame_rate # very fast frame rate for training the model
