<<<<<<< HEAD
"""Pygame renderer for the Pac-Man game."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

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
CELL_SIZE = 35         # preferred cell size in pixels
WINDOW_PX = 1000     # fixed window size (width and height)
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
        self.window_width = WINDOW_PX
        self.window_height = WINDOW_PX
        self.cell_size = cell_size
        self.rows: int = 0
        self.cols: int = 0
        self.offset_x: int = 0
        self.offset_y: int = 0
        self.screen: pygame.Surface
        self.maze_surface: pygame.Surface
        pygame.init()  # temporary should be initialized once in game/main
        self.font = pygame.font.SysFont(None, HUD_FONT_SIZE)
        self.set_grid(grid)
        self.screen = pygame.display.set_mode(
            (self.window_width, self.window_height))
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
        maze_w = self.cols * self.cell_size + max(1, self.cell_size // 10)
        maze_h = self.rows * self.cell_size + max(1, self.cell_size // 10)
        self.offset_x = (self.window_width - maze_w) // 2
        self.offset_y = (self.window_height - maze_h - HUD_HEIGHT) // 2

        if maze_w > WINDOW_PX or maze_h > WINDOW_PX:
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
        thickness = max(1, cs // 10)

        for row, line in enumerate(self.grid):
            for col, value in enumerate(line):
                px, py = col * cs, row * cs

                if value == ALL_WALLS:
                    rect = pygame.Rect(px, py, cs, cs)
                    pygame.draw.rect(surface, BLOCK_COLOR, rect)
                    pygame.draw.rect(surface, BLOCK_BORDER, rect, thickness)
                    continue

                if value & NORTH:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px, py), (px + cs, py), thickness)
                if value & EAST:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px + cs, py), (px + cs, py + cs),
                                     thickness)
                if value & SOUTH:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px, py + cs), (px + cs, py + cs),
                                     thickness)
                if value & WEST:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px, py), (px, py + cs), thickness)
        return surface

    # ------------------------------------------------------------ entities

    def _draw_collectibles(self) -> None:
        cs = self.cell_size
        for item in self.collectibles:
            if item.collected:
                continue
            radius = max(3, cs // 3) if item.super else max(1, cs // 10)
            pygame.draw.circle(self.screen, DOT_COLOR,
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
        points = [(cx, cy)]
        for i in range(steps + 1):
            angle = start + (end - start) * i / steps
            points.append((cx + radius * math.cos(angle),
                           cy + radius * math.sin(angle)))
        pygame.draw.polygon(self.screen, PACMAN_COLOR, points)

    def _draw_ghost(self, ghost: Ghost, index: int) -> None:
        cx, cy = self._center(ghost.x, ghost.y)
        r = self.cell_size * 0.4

        if ghost.edible:
            color = EDIBLE_COLOR
        else:
            color = GHOST_COLORS.get(
                ghost.name.lower(), GHOST_PALETTE[index % len(GHOST_PALETTE)])

        # body: round head + skirt with a wavy bottom edge
        skirt = [(cx - r, cy), (cx + r, cy), (cx + r, cy + r),
                 (cx + r * 2 / 3, cy + r * 0.7), (cx + r / 3, cy + r),
                 (cx, cy + r * 0.7), (cx - r / 3, cy + r),
                 (cx - r * 2 / 3, cy + r * 0.7), (cx - r, cy + r)]
        pygame.draw.polygon(self.screen, color, skirt)
        pygame.draw.circle(self.screen, color, (cx, cy), int(r))

        # eyes
        eye_r = max(2, int(r * 0.3))
        for sign in (-1, 1):
            eye = (int(cx + sign * r * 0.4), int(cy - r * 0.1))
            if ghost.edible:
                pygame.draw.circle(self.screen, TEXT_COLOR, eye,
                                   max(1, eye_r // 2))
            else:
                pygame.draw.circle(self.screen, TEXT_COLOR, eye, eye_r)
                pygame.draw.circle(self.screen, EDIBLE_COLOR, eye,
                                   max(1, eye_r // 2))

    def _draw_ghosts(self) -> None:
        for index, ghost in enumerate(self.ghosts):
            self._draw_ghost(ghost, index)

    # ------------------------------------------------------------ HUD

    def _draw_hud(self) -> None:
        pygame.draw.rect(self.screen, HUD_BG,
                         (0, self.window_height - HUD_HEIGHT,
                          self.window_width, HUD_HEIGHT))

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

    # ------------------------------------------------------------ frame

    def render(self, remain_time: int | None = None) -> None:
        """
        Draw one full frame. Pass remain_time to update the timer.
        """
        if remain_time is not None:
            self.remain_time = remain_time
        self.screen.fill(BACKGROUND)
        self.screen.blit(self.maze_surface, (self.offset_x, self.offset_y))
        self._draw_collectibles()
        self._draw_ghosts()
        self._draw_player()
        self._draw_hud()
        pygame.display.flip()


def main() -> None:
    """Test the renderer with a simple maze and some collectibles."""
    from .maze import Maze
    from .collectibles import Collectible
    from .ghosts import Ghost
    from .player import Player

    maze = Maze(seed=42, width=15, height=15)
    player = Player(x=1, y=1, grid=maze.grid)
    player.direction = (0, 1)  # moving down
    collectibles = [
        Collectible(x=3, y=3),
        Collectible(x=5, y=5),
        Collectible(x=8, y=8, super_bool=True),  # should not be in closed cell
    ]
    ghosts = [
        Ghost(x=10, y=10),
        Ghost(x=12, y=12),
    ]
    renderer = Renderer(
        grid=maze.grid,
        player=player,
        collectibles=collectibles,
        ghosts=ghosts,
        remain_time=30,
    )

    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        renderer.render(remain_time=max(0, renderer.remain_time - 1))
        clock.tick(1)  # Update once per second

    renderer.close()


if __name__ == "__main__":
    main()
=======
"""Pygame renderer for the Pac-Man game."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame
from .maze import Maze
from .configClass import Config
from .player import Player
from .collectible import Collectible
from .ghosts import Ghost
import random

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
CELL_SIZE = 100          # preferred cell size in pixels
MIN_CELL_SIZE = 10
MAX_WINDOW_PX = 1000     # big mazes are scaled down to fit this
MIN_WINDOW_WIDTH = 420  # keeps the HUD readable on narrow mazes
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
    Render the game maze, collectibles, player (pacman), ghosts and HUD (
    remaining time, remaining lives, current level, score) using Pygame.

    The renderer only reads the game state, it never modifies it. Call
    render() once per frame. Positions are grid coordinates: x is the
    column and y the row, so the cell is grid[y][x].
    """

    def __init__(self,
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
        self.cell_size = cell_size
        self.rows = 0
        self.cols = 0
        self.window_width = 0
        self.offset_x = 0
        self.screen: pygame.Surface
        self.maze_surface: pygame.Surface
        pygame.init()
        self.font = pygame.font.SysFont(None, HUD_FONT_SIZE)
        self.set_grid(grid)

    # ------------------------------------------------------------ setup

    def set_grid(self, grid: list[list[int]]) -> None:
        """Use a new maze: resize the window and redraw the static walls."""
        if not grid or not grid[0]:
            raise ValueError("grid must not be empty")
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])

        fit = MAX_WINDOW_PX // max(self.rows, self.cols)
        self.cell_size = max(MIN_CELL_SIZE, min(self.base_cell_size, fit))

        maze_w = self.cols * self.cell_size
        maze_h = self.rows * self.cell_size
        self.window_width = max(maze_w, MIN_WINDOW_WIDTH)
        self.offset_x = (self.window_width - maze_w) // 2

        self.screen = pygame.display.set_mode(
            (self.window_width, maze_h + HUD_HEIGHT))
        pygame.display.set_caption("Pac-Man")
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
        return (self.offset_x + x * cs + cs // 2, y * cs + cs // 2)

    # ------------------------------------------------------------ maze

    def _build_maze_surface(self, width: int, height: int) -> pygame.Surface:
        """Draw the walls once; they never change during a level."""
        surface = pygame.Surface((width, height))
        surface.fill(BACKGROUND)
        cs = self.cell_size
        thickness = max(1, cs // 10)

        for row, line in enumerate(self.grid):
            for col, value in enumerate(line):
                px, py = col * cs, row * cs

                if value == ALL_WALLS:
                    rect = pygame.Rect(px, py, cs, cs)
                    pygame.draw.rect(surface, BLOCK_COLOR, rect)
                    pygame.draw.rect(surface, BLOCK_BORDER, rect, thickness)
                    continue

                if value & NORTH:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px, py), (px + cs, py), thickness)
                if value & EAST:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px + cs, py), (px + cs, py + cs),
                                     thickness)
                if value & SOUTH:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px, py + cs), (px + cs, py + cs),
                                     thickness)
                if value & WEST:
                    pygame.draw.line(surface, WALL_COLOR,
                                     (px, py), (px, py + cs), thickness)
        return surface

    # ------------------------------------------------------------ entities

    def _draw_collectibles(self) -> None:
        cs = self.cell_size
        for item in self.collectibles:
            if item.collected:
                continue
            radius = max(3, cs // 3) if item.super else max(1, cs // 10)
            pygame.draw.circle(self.screen, DOT_COLOR,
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
        points = [(cx, cy)]
        for i in range(steps + 1):
            angle = start + (end - start) * i / steps
            points.append((cx + radius * math.cos(angle),
                           cy + radius * math.sin(angle)))
        pygame.draw.polygon(self.screen, PACMAN_COLOR, points)

    def _draw_ghost(self, ghost: Ghost, index: int) -> None:
        cx, cy = self._center(ghost.x, ghost.y)
        r = self.cell_size * 0.4

        if ghost.edible:
            color = EDIBLE_COLOR
        else:
            color = GHOST_COLORS.get(
                ghost.name.lower(), GHOST_PALETTE[index % len(GHOST_PALETTE)])

        # body: round head + skirt with a wavy bottom edge
        skirt = [(cx - r, cy), (cx + r, cy), (cx + r, cy + r),
                 (cx + r * 2 / 3, cy + r * 0.7), (cx + r / 3, cy + r),
                 (cx, cy + r * 0.7), (cx - r / 3, cy + r),
                 (cx - r * 2 / 3, cy + r * 0.7), (cx - r, cy + r)]
        pygame.draw.polygon(self.screen, color, skirt)
        pygame.draw.circle(self.screen, color, (cx, cy), int(r))

        # eyes
        eye_r = max(2, int(r * 0.3))
        for sign in (-1, 1):
            eye = (int(cx + sign * r * 0.4), int(cy - r * 0.1))
            if ghost.edible:
                pygame.draw.circle(self.screen, TEXT_COLOR, eye,
                                   max(1, eye_r // 2))
            else:
                pygame.draw.circle(self.screen, TEXT_COLOR, eye, eye_r)
                pygame.draw.circle(self.screen, EDIBLE_COLOR, eye,
                                   max(1, eye_r // 2))

    def _draw_ghosts(self) -> None:
        for index, ghost in enumerate(self.ghosts):
            self._draw_ghost(ghost, index)

    # ------------------------------------------------------------ HUD

    def _draw_hud(self) -> None:
        top = self.rows * self.cell_size
        pygame.draw.rect(self.screen, HUD_BG,
                         (0, top, self.window_width, HUD_HEIGHT))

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
                center=(slot * i + slot // 2, top + HUD_HEIGHT // 2))
            self.screen.blit(label, rect)

    # ------------------------------------------------------------ frame

    def render(self, remain_time: int | None = None) -> None:
        """Draw one full frame. Pass remain_time to update the timer."""
        if remain_time is not None:
            self.remain_time = remain_time
        self.screen.fill(BACKGROUND)
        self.screen.blit(self.maze_surface, (self.offset_x, 0))
        self._draw_collectibles()
        self._draw_ghosts()
        self._draw_player()
        self._draw_hud()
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
        Collectible(x=8, y=8, super_bool=True), # should not be in closed cell
    ]
    ghosts = [
        Ghost(x=10, y=10),
        Ghost(x=12, y=12),
    ]
    renderer = Renderer(
        grid=maze.grid,
        player=player,
        collectibles=collectibles,
        ghosts=ghosts,
        remain_time=30,
    )

    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        renderer.render(remain_time=max(0, renderer.remain_time - 1))
        clock.tick(1)  # Update once per second

    renderer.close()


if __name__ == "__main__":
    main()
>>>>>>> origin/main
