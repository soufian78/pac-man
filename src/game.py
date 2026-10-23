from .maze import Maze
from .player import Player
from .ghosts import Ghost
from .collectibles import Collectible

class Game:
    """Coordinate the main game objects."""

    def __init__(self) -> None:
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
        """Move the player if the destination is not a wall."""
        new_x = self.player.x + dx
        new_y = self.player.y + dy

        if not self.maze.is_wall(new_x, new_y):
            self.player.move(dx, dy)
            self.check_ghost_collision()

    def is_game_over(self) -> bool:
        """Check whether the player has lost all lives."""
        return self.player.lives <= 0
    
    def check_ghost_collision(self) -> None:
        """Check whether the player touches a ghost."""
        for ghost in self.ghosts:
            if self.player.x == ghost.x and self.player.y == ghost.y:
                self.player.lose_life()

    def run(self) -> None:
        """Run a simple text-based game loop."""
        while not self.is_game_over():
            print(f"Lives: {self.player.lives}")
            print(f"Score: {self.player.score}")
            print("Game is running.")

            break

        print("Game Over!")