
import pygame

from .renderer import Renderer, WINDOW_PX

from .collectibles import Collectible
from .ghosts import Ghost
from .maze import Maze
from .player import Player


class Game:
    """Coordinate the main game objects and game loop."""

    def __init__(self) -> None:
        """Initialize the game objects."""

        self.maze = Maze(seed=42, width=15, height=15)



        self.player = Player(1, 1)
        self.player_start = (self.player.x, self.player.y)
        self.ghosts = [
            Ghost(3, 2, "blinky"),
        ]
        self.ghost_start_positions = {
            ghost: (ghost.x, ghost.y)
            for ghost in self.ghosts
        }

        # Store the last movement time for each ghost.
        self.ghost_last_move = {
            ghost: 0 for ghost in self.ghosts
        }

        self.collectibles = [
            # Normal pellets
            Collectible(2, 1, 10),
            Collectible(3, 1, 10),
            Collectible(1, 2, 10),

            # Power pellet
            Collectible(2, 2, 50, super_bool=True),
        ]
        self.power_mode = False
        self.power_mode_duration = 8000  # 8 seconds
        self.power_mode_start = 0

        self.state = "playing"

        # Initialize Pygame and create the game window.
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_PX, WINDOW_PX))

        # Connect the renderer to the game objects.
        self.renderer = Renderer(
            self.screen,
            self.maze.grid,
            self.player,
            self.collectibles,
            self.ghosts,
            remain_time=90,
        )

        self.clock = pygame.time.Clock()
         

    def move_player(self, dx: int, dy: int) -> None:
        """Move player and handle collectibles and collisions."""

        if self.state != "playing":
            return

        # Prevent movement through walls.
        # change the direction even if there's a wall, so that Pac-Man can
        # face with its mouth the direction of the key press, even if he can't
        # move there.
        if self.maze.is_wall(self.player.x, self.player.y, dx, dy):
            self.player.direction = (dx, dy)
            return

        # Move Pac-Man.
        self.player.move(dx, dy)

        # Collect items.
        for item in self.collectibles:
            if not item.collected and item.is_at(
                self.player.x, self.player.y
            ):
                self.player.score += item.collect()

                if item.super:
                    self.activate_power_mode()

        # Check collision with ghosts.
        self.check_ghost_collision()

        # Check game state.
        if self.player.lives <= 0:
            self.state = "game_over"

        elif all(item.collected for item in self.collectibles):
            self.state = "won"



    def respawn(self) -> None:
        """Return the player and ghosts to their starting positions."""

        # Restore Pac-Man's starting position.
        self.player.x, self.player.y = self.player_start

        # Restore every ghost's starting position.
        for ghost in self.ghosts:
            ghost.x, ghost.y = self.ghost_start_positions[ghost]
            ghost.edible = False

        # Deactivate power mode.
        self.power_mode = False

        # Reset ghost movement timers.
        current_time = pygame.time.get_ticks()

        for ghost in self.ghosts:
            self.ghost_last_move[ghost] = current_time



    def check_ghost_collision(self) -> None:
        """Handle collision between Pac-Man and a ghost."""

        for ghost in self.ghosts:
            if self.player.x == ghost.x and self.player.y == ghost.y:
                if ghost.edible:
                    self.player.score += 200
                    ghost.x, ghost.y = self.ghost_start_positions[ghost]
                    ghost.edible = False
                else:
                    self.player.lose_life()

                    if self.player.lives <= 0:
                        self.state = "game_over"
                    else:
                        self.respawn()

                break


    def activate_power_mode(self) -> None:
        """Make all ghosts edible for a limited time."""

        self.power_mode = True
        self.power_mode_start = pygame.time.get_ticks()

        for ghost in self.ghosts:
            ghost.edible = True


    def update_power_mode(self) -> None:
        """Deactivate power mode when its duration expires."""

        if not self.power_mode:
            return

        current_time = pygame.time.get_ticks()

        if current_time - self.power_mode_start >= self.power_mode_duration:
            self.power_mode = False

            for ghost in self.ghosts:
                ghost.edible = False


    def update_ghosts(self) -> None:
        """Move ghosts when their individual timers expire."""

        if self.state != "playing":
            return

        current_time = pygame.time.get_ticks()

        for ghost in self.ghosts:

            last_move = self.ghost_last_move[ghost]

            # Check whether enough time has passed.
            if current_time - last_move >= ghost.move_delay:

                if ghost.edible:
                    ghost.escape(self.player, self.maze)
                else:
                    ghost.chase(self.player, self.maze, self.ghosts)

                self.ghost_last_move[ghost] = current_time

        # Check collisions after ghosts move.
        self.check_ghost_collision()

        # Stop if the player has lost all lives.
        if self.player.lives <= 0:
            self.state = "game_over"
            return



    def run(self) -> None:
        """Run the game event loop."""

        running = True

        try:
            while running:
                # Update power mode before moving ghosts.
                self.update_power_mode()

                # Update ghost positions.
                self.update_ghosts()

                # Handle user input and window events.
                for event in pygame.event.get():

                    if event.type == pygame.QUIT:
                        running = False

                    elif event.type == pygame.KEYDOWN:

                        if self.state != "playing":
                            continue

                        if event.key == pygame.K_UP:
                            self.move_player(0, -1)

                        elif event.key == pygame.K_DOWN:
                            self.move_player(0, 1)

                        elif event.key == pygame.K_LEFT:
                            self.move_player(-1, 0)

                        elif event.key == pygame.K_RIGHT:
                            self.move_player(1, 0)

                # Draw the current game state.
                self.renderer.render()

        finally:
            pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()