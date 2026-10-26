
import pygame

from .collectibles import Collectible
from .ghosts import Ghost
from .maze import Maze
from .player import Player


class Game:
    """Coordinate the main game objects and game loop."""

    def __init__(self) -> None:
        """Initialize the maze, player, ghosts, and collectibles."""
        self.maze = Maze([
            ["#", "#", "#", "#", "#"],
            ["#", ".", ".", ".", "#"],
            ["#", ".", ".", ".", "#"],
            ["#", "#", "#", "#", "#"],
        ])

        self.player = Player(1, 1)
        self.ghosts = [Ghost(3, 2)]
        self.collectibles = [
            Collectible(2, 1),
            Collectible(3, 1),
            Collectible(1, 2),
        ]

    
def move_player(self, dx: int, dy: int) -> None:
    """Move the player, collect items, and check game state."""
    if self.state != "playing":
        return

    new_x = self.player.x + dx
    new_y = self.player.y + dy

    if self.maze.is_wall(new_x, new_y):
        return

    self.player.move(dx, dy)

    for item in self.collectibles:
        if not item.collected and item.is_at(
            self.player.x, self.player.y
        ):
            self.player.score += item.collect()

    self.check_ghost_collision()

    if self.player.lives <= 0:
        self.state = "game_over"
    elif all(item.collected for item in self.collectibles):
        self.state = "won"


    def check_ghost_collision(self) -> None:
        """Remove a life if the player touches a ghost."""
        for ghost in self.ghosts:
            if self.player.x == ghost.x and self.player.y == ghost.y:
                self.player.lose_life()
                break

    def run(self) -> None:
        """Run the graphical game loop until the window is closed."""
        running = True

        try:
            while running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False

                    elif event.type == pygame.KEYDOWN:
                        if self.player.lives <= 0:
                            continue

                        if event.key == pygame.K_UP:
                            self.move_player(0, -1)
                        elif event.key == pygame.K_DOWN:
                            self.move_player(0, 1)
                        elif event.key == pygame.K_LEFT:
                            self.move_player(-1, 0)
                        elif event.key == pygame.K_RIGHT:
                            self.move_player(1, 0)


        finally:
            pygame.quit()
