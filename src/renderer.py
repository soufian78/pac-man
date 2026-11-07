import pygame
from .maze import Maze
from .configClass import Config
from .player import Player
from .collectible import Collectible
from .ghosts import Ghost
import random


class Renderer:
    """
    Render the game maze, collectibles, player (pacman), ghosts and HUD (
    remaining time, remaining lives, current level, score) using Pygame.
    """
    def __init__(self,
                 grid: list[list[int]],
                 player: Player,
                 collectibles: list[Collectible],
                 ghosts: list[Ghost],
                 remain_time: int) -> None:
        self.grid = grid
        self.player = player
        self.collectibles = collectibles
        self.ghosts = ghosts
        self.remain_time = remain_time
        pygame.init()
        self.screen = pygame.display.set_mode((, ))
        pygame.display.set_caption("Maze Game")
