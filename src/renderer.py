"""Pygame renderer for the Pac-Man game."""

from __future__ import annotations

import math
import time
from typing import TYPE_CHECKING

import pygame
from .graphics import Grfx

if TYPE_CHECKING:
    from .collectibles import Collectible
    from .ghosts import Ghost
    from .player import Player

# Wall bits of a grid cell (1 = closed)
NORTH = 1   # bit 0 (LSB)
EAST = 2    # bit 1
SOUTH = 4   # bit 2
WEST = 8    # bit 3
ALL_WALLS = 15

# Layout
CELL_SIZE = 35       # preferred cell size in pixels
WINDOW_PX = 800     # fixed window size (width and height)
HUD_HEIGHT = 32
HUD_FONT_SIZE = 35
LOW_TIME = 10           # seconds left before the timer turns red

# Colors
BACKGROUND = (20, 20, 24)
WALL_COLOR = (255, 255, 255)
BLOCK_COLOR = (66, 99, 214)       # fully closed cells (value 15)
BLOCK_BORDER = (150, 170, 240)
DOT_COLOR = (255, 255, 255)
PACMAN_COLOR = (255, 220, 0)
EDIBLE_COLOR = (33, 33, 255)
HUD_BG = (10, 10, 12)
TEXT_COLOR = (255, 255, 255)
LOW_TIME_COLOR = (255, 70, 70)

GHOST_COLORS = {
    "blinky": (255, 0, 0),
    "pinky": (255, 184, 255),
    "inky": (0, 255, 255),
    "clyde": (255, 184, 82),
}
GHOST_PALETTE = list(GHOST_COLORS.values())


class Renderer:
    """
    Render the game's mazes, collectibles, player (pacman), ghosts and HUD (
    remaining time, remaining lives, current level, score) using Pygame.

    The renderer only reads the game state, it never modifies it. Positions are
    grid coordinates: x is the column and y the row, so the cell is grid[y][x].

    methods:
        set_grid(grid): use a new maze: redraw the static walls.
        load_level(grid, player, collectibles, ghosts, remain_time):
            switch to the next level.
        render(remain_time): draw one full frame. Pass remain_time to update
            the timer. It is called once per frame.
    """

    def __init__(self,
                 screen: pygame.Surface,
                 grid: list[list[int]],
                 player: Player,
                 collectibles: list[Collectible],
                 ghosts: list[Ghost],
                 remain_time: int,
                 cell_size: int = CELL_SIZE) -> None:
        self.grid = grid
        self.player = player
        self.collectibles = collectibles
        self.ghosts = ghosts
        self.remain_time = remain_time
        self.base_cell_size = cell_size
        self.window_width, self.window_height = screen.get_size()
        self.cell_size = cell_size
        self.rows: int = 0
        self.cols: int = 0
        self.offset_x: int = 0
        self.offset_y: int = 0
        self.screen = screen
        self.font = pygame.font.Font(None, HUD_FONT_SIZE)
        self.big_font = pygame.font.Font(None, 90)

        self.small_font = pygame.font.Font(None, 24)

        self.set_grid(grid)
        pygame.display.set_caption("Pac-Man")

    # ------------------------------------------------------------ setup

    def set_grid(self, grid: list[list[int]]) -> None:
        """
        Use a new maze: redraw the static walls.
        """
        if not grid or not grid[0]:
            raise ValueError("grid must not be empty")
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        fit = min((self.window_width - 5) // self.cols,
                  (self.window_height - HUD_HEIGHT - 5) // self.rows)
        self.cell_size = max(8, min(self.base_cell_size, fit))
        maze_w = self.cols * self.cell_size + max(1, self.cell_size // 10)
        maze_h = self.rows * self.cell_size + max(1, self.cell_size // 10)
        self.offset_x = (self.window_width - maze_w) // 2
        self.offset_y = (self.window_height - maze_h - HUD_HEIGHT) // 2

        if (maze_w > self.window_width
                or maze_h > self.window_height - HUD_HEIGHT):
            raise ValueError("maze too large for the window")
        self.maze_surface = self._build_maze_surface(maze_w, maze_h)

    def load_level(self,
                   grid: list[list[int]],
                   player: Player,
                   collectibles: list[Collectible],
                   ghosts: list[Ghost],
                   remain_time: int) -> None:
        """Switch to the next level."""
        self.player = player
        self.collectibles = collectibles
        self.ghosts = ghosts
        self.remain_time = remain_time
        self.set_grid(grid)

    def close(self) -> None:
        """Shut Pygame down."""
        pygame.quit()

    # ------------------------------------------------------------ helpers

    def _center(self, x: int, y: int) -> tuple[int, int]:
        """Pixel coordinates of the center of cell (x, y)."""
        cs = self.cell_size
        return (self.offset_x + x * cs + cs // 2,
                self.offset_y + y * cs + cs // 2)

    # ------------------------------------------------------------ maze

    def _build_maze_surface(self, width: int, height: int) -> pygame.Surface:
        """Draw the walls once; they never change during a level."""
        surface = pygame.Surface((width, height))
        surface.fill(BACKGROUND)
        cs = self.cell_size

        for row, line in enumerate(self.grid):
            for col, value in enumerate(line):
                px, py = col * cs, row * cs

                if value == ALL_WALLS:
                    rect = pygame.Rect(px, py, cs, cs)
                    Grfx.draw_rect(surface, BLOCK_COLOR, (px, py), rect.width,
                                   rect.height)
                    Grfx.draw_rect(surface, BLOCK_BORDER, (px, py), rect.width,
                                   rect.height)
                    continue

                if value & NORTH:
                    Grfx.draw_line(surface, WALL_COLOR,
                                   (px, py), (px + cs, py))
                if value & EAST:
                    Grfx.draw_line(surface, WALL_COLOR,
                                   (px + cs, py), (px + cs, py + cs))
                if value & SOUTH:
                    Grfx.draw_line(surface, WALL_COLOR,
                                   (px, py + cs), (px + cs, py + cs))
                if value & WEST:
                    Grfx.draw_line(surface, WALL_COLOR,
                                   (px, py), (px, py + cs))
        return surface

    # ------------------------------------------------------------ entities

    def _draw_collectibles(self) -> None:
        cs = self.cell_size
        for item in self.collectibles:
            if item.collected:
                continue
            radius = max(3, cs // 3) if item.is_power else max(1, cs // 10)
            Grfx.draw_circle(self.screen, DOT_COLOR,
                             self._center(item.x, item.y), radius)

    def _draw_player(self) -> None:
        """Pac-Man: a disc whose mouth opens toward its direction."""
        cx, cy = self._center(self.player.x, self.player.y)
        radius = self.cell_size * 0.4
        dx, dy = self.player.direction
        heading = math.atan2(dy, dx)  # screen y axis points down!? sinon add -

        # mouth opens and closes over time
        half_mouth = 0.6
        start = heading + half_mouth
        end = heading - half_mouth + 2 * math.pi  # end > start for big arc

        steps = 24
        points: list[tuple[float, float]] = [(cx, cy)]
        for i in range(steps + 1):
            angle = start + (end - start) * i / steps
            points.append((cx + radius * math.cos(angle),
                           cy + radius * math.sin(angle)))
        Grfx.draw_polygon(self.screen, PACMAN_COLOR, points)

    def _draw_ghost(self, ghost: Ghost, index: int) -> None:
        cx, cy = self._center(ghost.x, ghost.y)
        r = self.cell_size * 0.4
        if ghost.frozen:
            color = (140, 150, 170)
        elif ghost.edible:
            ticks = int(time.perf_counter() * 1000)
            if ghost.flashing and (ticks // 200) % 2:
                color = (255, 255, 255)
            else:
                color = EDIBLE_COLOR
        else:
            color = GHOST_COLORS.get(
                ghost.name.lower(), GHOST_PALETTE[index % len(GHOST_PALETTE)])
        # body: round head + skirt with a wavy bottom edge
        skirt = [(cx - r, cy), (cx + r, cy), (cx + r, cy + r),
                 (cx + r * 2 / 3, cy + r * 0.7), (cx + r / 3, cy + r),
                 (cx, cy + r * 0.7), (cx - r / 3, cy + r),
                 (cx - r * 2 / 3, cy + r * 0.7), (cx - r, cy + r)]
        Grfx.draw_polygon(self.screen, color, skirt)
        Grfx.draw_circle(self.screen, color, (cx, cy), int(r))

        # eyes
        eye_r = max(2, int(r * 0.3))
        for sign in (-1, 1):
            eye = (int(cx + sign * r * 0.4), int(cy - r * 0.1))
            if ghost.edible:
                Grfx.draw_circle(self.screen, TEXT_COLOR, eye,
                                 max(1, eye_r // 2))
            else:
                Grfx.draw_circle(self.screen, TEXT_COLOR, eye, eye_r)
                Grfx.draw_circle(self.screen, EDIBLE_COLOR, eye,
                                 max(1, eye_r // 2))

    def _draw_ghosts(self) -> None:
        """Draw every ghost that is currently alive."""
        for index, ghost in enumerate(self.ghosts):
            if ghost.dead:
                continue
            self._draw_ghost(ghost, index)

    # ------------------------------------------------------------ HUD

    def _draw_hud(self) -> None:
        # Grfx.draw_rect(self.screen, HUD_BG,
        #                  (self.window_height - HUD_HEIGHT,
        #                   self.window_width, HUD_HEIGHT))
        Grfx.draw_rect(self.screen, HUD_BG,
                       (0, self.window_height - HUD_HEIGHT),
                       self.window_width, HUD_HEIGHT)

        items = [
            (f"Score: {self.player.score}", TEXT_COLOR),
            (f"Lives: {self.player.lives}", TEXT_COLOR),
            (f"Level: {self.player.level}", TEXT_COLOR),
            (f"Time: {self.remain_time}",
             LOW_TIME_COLOR if self.remain_time <= LOW_TIME else TEXT_COLOR),
        ]
        slot = self.window_width // len(items)
        for i, (text, color) in enumerate(items):
            label = self.font.render(text, True, color)
            rect = label.get_rect(
                center=(slot * i + slot // 2,
                        self.window_height - HUD_HEIGHT // 2))
            self.screen.blit(label, rect)

    def _draw_overlay(self, state: str, name: str = "",
                      message: str = "") -> None:
        """Dim the screen and show the end screen with the name prompt."""
        if state == "playing":
            return
        veil = pygame.Surface((self.window_width, self.window_height),
                              pygame.SRCALPHA)
        veil.fill((0, 0, 0, 170))
        self.screen.blit(veil, (0, 0))
        cx, cy = self.window_width // 2, self.window_height // 2
        title = self.big_font.render("", True, PACMAN_COLOR)
        lines: list[tuple[pygame.Surface, int]] = []

        if state == "won" or state == "game_over":
            won = state == "won"
            title = self.big_font.render(
                "YOU WIN" if won else "GAME OVER", True,
                PACMAN_COLOR if won else LOW_TIME_COLOR)
            lines = [
                (title, -90),
                (self.font.render(f"Final score: {self.player.score}", True,
                                  TEXT_COLOR), -10),
                (self.font.render(f"Name: {name}_", True, PACMAN_COLOR), 35),
                (self.font.render("ENTER: save    ESC: skip", True,
                                  TEXT_COLOR), 80),
            ]
        elif state == "paused":
            title = self.big_font.render("PAUSED", True, PACMAN_COLOR)
            lines = [
                (title, -30),
                (self.font.render("Press P to resume", True, TEXT_COLOR), 10),
                (self.font.render("Press M to give up the game "
                                  "and return to the main menu",
                                  True, TEXT_COLOR), 40),
            ]
        if message:
            for enum, line in enumerate(message.splitlines()):
                lines.append(
                    (self.font.render(line, True, LOW_TIME_COLOR),
                     125 + 30 * enum))
        for surface, dy in lines:
            self.screen.blit(surface,
                             surface.get_rect(center=(cx, cy + dy)))

    def _draw_toast(self, text: str) -> None:
        """Show a short message near the top of the maze (cheat feedback)."""
        if not text:
            return
        label = self.font.render(text, True, PACMAN_COLOR)
        rect = label.get_rect(center=(self.window_width // 2, 70))
        # Grfx.draw_rect(self.screen, HUD_BG, rect.inflate(30, 16).bottomleft,
        #                rect.width + 30, rect.height + 16)
        self.screen.blit(label, rect)
    def render(self, remain_time: int | None = None, state: str = "playing",
               name: str = "", message: str = "", toast: str = "") -> None:
        """Draw one full frame. Pass remain_time to update the timer."""
        if remain_time is not None:
            self.remain_time = remain_time
        self.screen.fill(BACKGROUND)
        self.screen.blit(self.maze_surface, (self.offset_x, self.offset_y))
        self._draw_collectibles()
        self._draw_ghosts()
        self._draw_player()
        self._draw_hud()

        self._draw_toast(toast)

        self._draw_overlay(state, name, message)
        pygame.display.flip()


def main() -> None:
    """Test the renderer with a simple maze and some collectibles."""
    from .maze import Maze
    from .collectibles import Collectible
    from .ghosts import Ghost
    from .player import Player

    maze = Maze(seed=42, width=15, height=15)
    player = Player(x=1, y=1)
    player.direction = (0, 1)  # moving down
    collectibles = [
        Collectible(x=3, y=3),
        Collectible(x=5, y=5),
        Collectible(x=8, y=8, is_power=True),  # should not be in closed cell
    ]
    ghosts = [
        Ghost(x=10, y=10),
        Ghost(x=12, y=12),
    ]

    pygame.init()
    screen = pygame.display.set_mode((WINDOW_PX, WINDOW_PX))
    renderer = Renderer(
        screen,
        grid=maze.grid,
        player=player,
        collectibles=collectibles,
        ghosts=ghosts,
        remain_time=30,
    )

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        renderer.render(remain_time=max(0, renderer.remain_time - 1))
        time.sleep(1)  # Update once per second

    renderer.close()


if __name__ == "__main__":
    main()
