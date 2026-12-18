import random
import secrets

import pygame

from .collectibles import Collectible
from .config_loader import Config
from .ghosts import Ghost
from .highscore import MAX_NAME_LEN, ScoresParser
from .maze import Maze, _nearest
from .menu import Menu, PauseMenu
from .player import Player
from .renderer import Renderer, WINDOW_PX
DIRECTIONS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}
FAST_DELAY = 60   # player move delay (ms) with the speed cheat
GHOST_RESPAWN_MS = 5000   # subject: respawn after 5 or 10 seconds
class Game:
    """Coordinate the main game objects and game loop."""
    ALL_GHOSTS = ["blinky", "pinky", "inky", "clyde"]

    def __init__(self, config: Config) -> None:
        """Create the game objects, the window and the menus."""
        self.config = config
        self.max_levels = len(config.levels)
        self.time_limit = config.level_max_time * 1000
        self.initial_lives = config.lives

        self.player = Player(1, 1)
        self.player.lives = config.lives
        self.player_start = (self.player.x, self.player.y)

        self.state = "playing"      # playing, game_over or won
        self.view = "menu"          # menu or game
        self.running = True
        self.paused = False
        self.pause_started = 0
        self.started = False
        self.start_time = 0

        self.power_mode = False
        self.power_mode_duration = 8000  # 8 seconds
        self.power_mode_start = 0
        self.base_player_delay = 150
        self.player_move_delay = self.base_player_delay
        self.player_last_move = 0
        self.next_direction = (0, 0)

        self.cheat_mode = False
        self.invincible = False
        self.ghosts_frozen = False
        self.toast = ""
        self.toast_until = 0
        self.name_buffer = ""
        self.name_message = ""
        self.highscores = ScoresParser(config.highscore_filename)

        self._build_level()

        pygame.init()
        screen_h = pygame.display.Info().current_h
        side = max(500, min(WINDOW_PX, screen_h - 120))
        self.screen = pygame.display.set_mode((side, side))
        self.menu = Menu(self.screen, self.highscores)
        self.pause_menu = PauseMenu(self.screen)
        self.renderer = Renderer(
            self.screen, self.maze.grid, self.player, self.collectibles,
            self.ghosts, remain_time=self.time_limit // 1000)
        self.clock = pygame.time.Clock()

    @property
    def remaining_seconds(self) -> int:
        """Seconds left on the level clock."""
        if not self.started:
            return self.time_limit // 1000
        now = self.pause_started if self.paused else pygame.time.get_ticks()
        return max(0, (self.time_limit - (now - self.start_time)) // 1000)

    def resolve_player_tile(self) -> None:
        for item in self.collectibles:
            if not item.collected and item.is_at(self.player.x, self.player.y):
                self.player.score += item.collect()
                if item.is_power:
                    self.activate_power_mode()

        self.check_ghost_collision()
        self.update_state()

    def update_player(self) -> None:
        """
        update the player position if enough time has passed since the last
        move, and if the next direction is valid (not a wall)."""
        if self.state != "playing" or not self.started:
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
            if self.player.level >= self.max_levels:
                self.state = "won"
            else:
                self.next_level()
        elif self.started and self.remaining_seconds <= 0:
            self.state = "game_over"

    def respawn(self) -> None:
        self.player.x, self.player.y = self.player_start
        now = pygame.time.get_ticks()
        for ghost in self.ghosts:
            ghost.x, ghost.y = ghost.start
            ghost.edible = False
            ghost.dead = False
            ghost.last_move = now
        self.power_mode = False

    def check_ghost_collision(self) -> None:
        """Handle contact between Pac-Man and the ghosts."""
        for ghost in self.ghosts:
            if ghost.dead:
                continue
            if (self.player.x, self.player.y) != (ghost.x, ghost.y):
                continue
            if ghost.edible:
                self.player.score += self.config.points_per_ghost
                ghost.x, ghost.y = ghost.start
                ghost.edible = False
                ghost.dead = True
                ghost.respawn_at = pygame.time.get_ticks() + GHOST_RESPAWN_MS
            else:
                if self.invincible:
                    continue
                self.player.lose_life()
                if self.player.lives > 0:
                    self.respawn()
                return  # positions were reset, stop checking



    def activate_power_mode(self) -> None:
        """Make all ghosts edible for a limited time."""

        self.power_mode = True
        self.power_mode_start = pygame.time.get_ticks()

        for ghost in self.ghosts:
            if not ghost.dead:
                ghost.edible = True


    def update_power_mode(self) -> None:
        """Make ghosts flash, then normal again when power mode expires."""
        if not self.power_mode:
            return
        elapsed = pygame.time.get_ticks() - self.power_mode_start
        for ghost in self.ghosts:
            ghost.flashing = self.power_mode_duration - elapsed <= 2000
        if elapsed >= self.power_mode_duration:
            self.power_mode = False
            for ghost in self.ghosts:
                ghost.edible = False
                ghost.flashing = False
    @property
    def cheat_label(self) -> str:
        """Legend shown on screen while cheat mode is on."""
        if not self.cheat_mode:
            return ""

        def tag(text: str, on: bool) -> str:
            return f"{text}*" if on else text

        fast = self.player_move_delay != self.base_player_delay
        parts = [
            tag("F2 invincible", self.invincible),
            "F3 skip level",
            tag("F4 freeze ghosts", self.ghosts_frozen),
            "F5 +1 life",
            tag("F6 speed", fast),
        ]
        return "CHEAT  " + "  ".join(parts) + "   (* = on, F1 = off)"



    def update_ghosts(self) -> None:
        """Move ghosts when their individual timers expire."""
        if (self.state != "playing" or not self.started
                or self.ghosts_frozen):
            return

        now = pygame.time.get_ticks()
        for ghost in self.ghosts:
            if ghost.dead:
                if now >= ghost.respawn_at:
                    ghost.dead = False
                    ghost.last_move = now
                continue
            if now - ghost.last_move >= ghost.move_delay:
                if ghost.edible:
                    ghost.escape(self.player, self.maze)
                else:
                    ghost.chase(self.player, self.maze, self.ghosts)
                ghost.last_move = now

        self.check_ghost_collision()
        self.update_state()





    def reset(self) -> None:
        self.player.score = 0
        self.player.lives = self.initial_lives
        self.player.level = 1
        self._load_level()

    def _build_level(self) -> None:
        """Create the maze, ghosts and pellets for the current level."""
        level = self.player.level
        size = self.config.levels[level - 1]
        pacgums = self.config.pacgum
        seed = self.config.seed if level == 1 else secrets.randbelow(2**32)
        self.maze = Maze(seed=seed, width=size.width, height=size.height)
        w, h = self.maze.width, self.maze.height

        # Player: the walkable cell closest to the middle of the maze.
        self.player_start = _nearest((w // 2-1, h // 2),
                                    self.maze.walkable_cells())
        self.player.x, self.player.y = self.player_start
        cells = self.maze.reachable_cells(self.player_start)

        # Super-pacgums on the cells closest to the 4 corners.
        corners = [(w - 1, 0), (0, 0), (w - 1, h - 1), (0, h - 1)]
        power_cells = {_nearest(c, cells) for c in corners}

        # One ghost per corner (blinky, pinky, inky, clyde), next to its
        # super-pacgum.
        free = cells - power_cells - {self.player_start}
        self.ghosts = [
            Ghost(*_nearest(corner, free), name)
            for corner, name in zip(corners, self.ALL_GHOSTS)
        ]

        # Ghosts get 10% faster each level (never below 80 ms).
        for ghost in self.ghosts:
            ghost.move_delay = max(
                80, int(ghost.move_delay * 0.9 ** (level - 1)))

        # Pellets on every reachable cell except the player and ghost spawns.
        reserved = {self.player_start, *(g.start for g in self.ghosts)}
        cfg = self.config
        super_collectibles = [
            Collectible(x, y, cfg.points_per_super_pacgum, is_power=True)
            for x, y in sorted(power_cells)
        ]
        collectibles = [
            Collectible(x, y, cfg.points_per_pacgum)
            for x, y in list(cells - reserved - power_cells)[:pacgums]
        ]
        self.collectibles = super_collectibles + collectibles
        # self.collectibles = [
        #     Collectible(x, y, 50, is_power=True) if (x, y) in power
        #     else Collectible(x, y, 10)
        #     for x, y in open_cells
        # ]
        # for c in self.collectibles[1:]:
        #     c.collected = True

    def _load_level(self) -> None:
        """Build the current level and hand it to the renderer."""
        self._build_level()
        self.player.direction = (0, 0)
        self.next_direction = (0, 0)
        self.power_mode = False
        self.started = False
        self.state = "playing"
        self.renderer.load_level(
            self.maze.grid, self.player, self.collectibles, self.ghosts,
            self.time_limit // 1000,
        )

    def next_level(self) -> None:
        self.player.level += 1
        self._load_level()



    def start_round(self) -> None:
        """Begin ghosts and timer on the first player input."""
        now = pygame.time.get_ticks()
        self.started = True
        self.start_time = now
        for ghost in self.ghosts:
            ghost.last_move = now
    def handle_name_input(self, event: pygame.event.Event) -> None:
        """Edit the highscore name on the win and game-over screens."""
        if event.key == pygame.K_RETURN:
            ok, message = self.highscores.add_score(
                self.name_buffer, self.player.score)
            if ok:
                self._leave_end_screen()
            else:
                self.name_message = message
        elif event.key == pygame.K_ESCAPE:
            self._leave_end_screen()          # skip saving
        elif event.key == pygame.K_BACKSPACE:
            self.name_buffer = self.name_buffer[:-1]
        else:
            char = event.unicode
            if (len(char) == 1 and (char.isalnum() or char == " ")
                    and len(self.name_buffer) < MAX_NAME_LEN):
                self.name_buffer += char
    def _announce(self, text: str) -> None:
        """Show a short message on screen for two seconds."""
        self.toast = text
        self.toast_until = pygame.time.get_ticks() + 2000

    @property
    def toast_text(self) -> str:
        """Current message, or "" once it has expired."""
        return self.toast if pygame.time.get_ticks() < self.toast_until else ""

    def handle_pause_key(self, key: int) -> None:
        """P pauses the game, and unpauses it."""
        if key == pygame.K_p:
            if self.state == "playing":
                self.state = "paused"
                self.start_pause = pygame.time.get_ticks()
                self._announce("Game paused")
            elif self.state == "paused":
                self.state = "playing"
                self.paused_time += pygame.time.get_ticks() - self.start_pause
                self._announce("Game resumed")
        elif key == pygame.K_m and self.state == "paused":
            self.state = "menu"
            self._announce("Game aborted, back to menu")


    def handle_cheat_key(self, key: int) -> None:
        """F1 toggles cheat mode; F2-F6 are the cheats (only when it is on)."""
        def state(flag: bool) -> str:
            return "ON" if flag else "OFF"

        if key == pygame.K_F1:
            self.cheat_mode = not self.cheat_mode
            if not self.cheat_mode:
                self.invincible = False
                self.ghosts_frozen = False
                self.player_move_delay = self.base_player_delay
            self._announce(f"Cheat mode {state(self.cheat_mode)}")
            return
        if not self.cheat_mode:
            return
        if key == pygame.K_F2:
            self.invincible = not self.invincible
            self._announce(f"Invincible {state(self.invincible)}")
        elif key == pygame.K_F3:
            self._announce("Level skipped")
            self.skip_level()
        elif key in (pygame.K_F4, pygame.K_f):   # K_f: for keyboards without F4
            self.ghosts_frozen = not self.ghosts_frozen
            self._announce(f"Ghosts frozen {state(self.ghosts_frozen)}")
        elif key == pygame.K_F5:
            self.player.lives += 1
            self._announce(f"Lives: {self.player.lives}")
        elif key == pygame.K_F6:
            fast = self.player_move_delay == self.base_player_delay
            self.player_move_delay = (
                FAST_DELAY if fast else self.base_player_delay)
            self._announce(f"Fast player {state(fast)}")
    def skip_level(self) -> None:
        """Cheat: mark every pellet as eaten, which wins the level."""
        for item in self.collectibles:
            item.collected = True
        self.update_state()


    def _leave_end_screen(self) -> None:
        """Clear the name prompt and return to the main menu."""
        self.name_buffer = ""
        self.name_message = ""
        self.menu.page = "main"
        self.view = "menu"


    def pause(self) -> None:
        """Freeze the game and open the pause menu."""
        self.paused = True
        self.pause_started = pygame.time.get_ticks()
        self.pause_menu.open()

    def resume(self) -> None:
        """Unfreeze the game, shifting every timer by the pause duration."""
        delta = pygame.time.get_ticks() - self.pause_started
        self.start_time += delta
        self.power_mode_start += delta
        self.player_last_move += delta
        for ghost in self.ghosts:
            ghost.last_move += delta
            ghost.respawn_at += delta     # remove if you have no ghost respawn
        self.paused = False

    def _menu_frame(self, events: list[pygame.event.Event]) -> None:
        """Handle one frame of the main menu."""
        for event in events:
            action = self.menu.handle_event(event)
            if action == "quit":
                self.running = False
            elif action == "start":
                self.reset()
                self.view = "game"
        if self.view == "menu":
            self.menu.draw()

    def _game_frame(self, events: list[pygame.event.Event]) -> None:
        """Update and draw one frame of the game."""
        if not self.paused and self.state == "playing":
            self.update_power_mode()
            self.update_player()
            self.update_ghosts()
            self.update_state()

        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif self.paused:
                action = self.pause_menu.handle_event(event)
                if action == "resume":
                    self.resume()
                elif action == "menu":
                    self.paused = False
                    self.menu.page = "main"
                    self.view = "menu"
            elif event.type == pygame.KEYDOWN:
                if self.state != "playing":
                    self.handle_name_input(event)
                elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.pause()
                else:
                    self.handle_cheat_key(event.key)
                    if event.key in DIRECTIONS:
                        self.next_direction = DIRECTIONS[event.key]
                        if not self.started:
                            self.start_round()

        if self.view != "game":
            return
        for ghost in self.ghosts:
            ghost.frozen = self.ghosts_frozen
        self.renderer.render(
            self.remaining_seconds, self.state, self.name_buffer,
            self.name_message, cheat=self.cheat_mode,
            toast=self.toast_text,
            overlay=self.pause_menu.draw if self.paused else None)

    def run(self) -> None:
        """Run the main loop: menu, game, pause and end screens."""
        try:
            while self.running:
                events = pygame.event.get()
                if self.view == "menu":
                    self._menu_frame(events)
                else:
                    self._game_frame(events)
                self.clock.tick(60)
        finally:
            pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
