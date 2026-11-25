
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
        self.initial_lives = self.player.lives
        self.player_start = (self.player.x, self.player.y)
        self.ghosts = [
            Ghost(3, 2, "pinky"),
        ]
        
        cells = self.maze.reachable_cells(self.player_start)
        px, py = self.player_start
        far = sorted(cells, key=lambda c: abs(c[0] - px) + abs(c[1] - py),
             reverse=True)
        ghost_names = ["pinky"]
        self.ghosts = [
            Ghost(x, y, name) for (x, y), name in zip(far, ghost_names)
        ]
        reserved = {self.player_start, *(g.start for g in self.ghosts)}
        open_cells = sorted(c for c in cells if c not in reserved)

        # One power pellet near each corner of the maze.
        w, h = self.maze.width - 1, self.maze.height - 1
        corners = [(0, 0), (w, 0), (0, h), (w, h)]
        power = {
            min(open_cells, key=lambda c: abs(c[0] - cx) + abs(c[1] - cy))
            for cx, cy in corners
        }


        self.collectibles = [
            Collectible(x, y, 50, is_power=True) if (x, y) in power
            else Collectible(x, y, 10)
            for x, y in open_cells
        ]
        self.power_mode = False
        self.power_mode_duration = 8000  # 8 seconds
        self.power_mode_start = 0

        self.state = "playing"
        
        self.time_limit = 90_000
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
            remain_time=self.time_limit // 1000,
        )
        self.player_move_delay = 150
        self.player_last_move = 0
        self.next_direction = (0, 0)

        
        
        self.clock = pygame.time.Clock()
        self.start_time = pygame.time.get_ticks()

    @property
    def remaining_seconds(self) -> int:
        elapsed = pygame.time.get_ticks() - self.start_time
        return max(0, (self.time_limit - elapsed) // 1000)

    def resolve_player_tile(self) -> None:
        for item in self.collectibles:
            if not item.collected and item.is_at(self.player.x, self.player.y):
                self.player.score += item.collect()
                if item.is_power:
                    self.activate_power_mode()

        self.check_ghost_collision()
        self.update_state()

    def update_player(self) -> None:
        if self.state != "playing":
            return

        now = pygame.time.get_ticks()
        if now - self.player_last_move < self.player_move_delay:
            return
        self.player_last_move = now

        px, py = self.player.x, self.player.y
        nx, ny = self.next_direction

        if (nx, ny) != (0, 0):
            if not self.maze.is_wall(px, py, nx, ny):
                self.player.direction = (nx, ny)      # buffered turn
            elif self.maze.is_wall(px, py, *self.player.direction):
                self.player.direction = (nx, ny)      # stuck: just face it

        dx, dy = self.player.direction
        if (dx, dy) == (0, 0) or self.maze.is_wall(px, py, dx, dy):
            return

        self.player.move(dx, dy)
        self.resolve_player_tile()

    def update_state(self) -> None:
        """Update the game state: game over, won, or still playing."""

        if self.state != "playing":
            return

        if self.player.lives <= 0:
            self.state = "game_over"
        elif all(item.collected for item in self.collectibles):
            self.state = "won"
        elif self.remaining_seconds <= 0:
            self.state = "game_over"

    def respawn(self) -> None:
        self.player.x, self.player.y = self.player_start
        now = pygame.time.get_ticks()
        for ghost in self.ghosts:
            ghost.x, ghost.y = ghost.start
            ghost.edible = False
            ghost.last_move = now
        self.power_mode = False


    def check_ghost_collision(self) -> None:
        for ghost in self.ghosts:
            if (self.player.x, self.player.y) != (ghost.x, ghost.y):
                continue
            if ghost.edible:
                self.player.score += 200
                ghost.x, ghost.y = ghost.start
                ghost.edible = False
            else:
                self.player.lose_life()
                if self.player.lives > 0:
                    self.respawn()
                return  # positions were reset, stop checking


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

            last_move = ghost.last_move

            # Check whether enough time has passed.
            if current_time - last_move >= ghost.move_delay:

                if ghost.edible:
                    ghost.escape(self.player, self.maze)
                else:
                    ghost.chase(self.player, self.maze, self.ghosts)

                ghost.last_move = current_time

        # Check collisions after ghosts move.
        self.check_ghost_collision()

        # Stop if the player has lost all lives.
        self.update_state()


    def reset(self) -> None:
        """Restart the round without recreating the objects."""
        self.player.score = 0
        self.player.lives = self.initial_lives
        self.player.direction = (0, 0)
        self.next_direction = (0, 0)
        for item in self.collectibles:
            item.collected = False
        self.respawn()  # player and ghost positions, power mode, ghost timers
        self.start_time = pygame.time.get_ticks()
        self.state = "playing"
        self.player.lives = self.initial_lives
    def run(self) -> None:
        """Run the game event loop."""

        running = True

        try:
            while running:
                self.update_power_mode()
                self.update_player()      # new
                self.update_ghosts()
                self.update_state()

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.KEYDOWN:
                        if self.state != "playing":
                            if event.key == pygame.K_r:
                                self.reset()
                        elif event.key == pygame.K_UP:
                            self.next_direction = (0, -1)
                        elif event.key == pygame.K_DOWN:
                            self.next_direction = (0, 1)
                        elif event.key == pygame.K_LEFT:
                            self.next_direction = (-1, 0)
                        elif event.key == pygame.K_RIGHT:
                            self.next_direction = (1, 0)

                self.renderer.render(self.remaining_seconds, self.state)
                pygame.display.set_caption(
                    f"Pacman - {self.state} - time {self.remaining_seconds}s"
                    + (" - press R" if self.state != "playing" else "")
                )
                self.clock.tick(60)

        finally:
            pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()