"""
Simple static main menu:
◦ Start Game - Allows the player to start a new game.
◦ View Highscores - Displays the Top 10 scores with player names.
◦ Instructions - Shows the game controls and rules.
◦ Exit - Closes the game application."""

from __future__ import annotations
import pygame
from .renderer import (
    BACKGROUND, PACMAN_COLOR, TEXT_COLOR, WINDOW_PX)
from .highscore import ScoresParser
from .graphics import Grfx
import time

FPS = 60
frame_duration = 1 / FPS

TITLE = "PAC-MAN"
MAX_SCORES = 10
MAX_NAME_LEN = 10
FPS = 30

PANEL_BG = (12, 12, 36)
EMPTY_COLOR = (80, 80, 100)
MEDALS = [(255, 215, 0), (200, 200, 215), (205, 127, 50)]

INSTRUCTIONS: list[str] = [
    "CONTROLS",
    "Arrows / WASD : move",
    "P : pause / resume",
    "Enter : confirm      Esc : quit",
    "",
    "CHEAT MODE (press F1 first)",
    "F2 invincible    F3 skip level",
    "F4 / F freeze ghosts",
    "F5 +1 life       F6 fast player",
    "",
    "RULES",
    "Eat every pacgum to clear the level",
    "Super-pacgums (corners) make ghosts edible",
    "Ghosts respawn 5s after being eaten",
    "Touched by a ghost = lose a life",
    "Timer starts at your first move",
    "Time runs out = game over",
    "Ghosts get faster each level",
]


class Menu:
    """
    Main menu: large yellow title, the 10 best high scores read from
    a JSON file (hollow bullets for empty slots), game instructions,
    and a start message.

    Use run() for a blocking loop that returns True when SPACE is pressed
    (False if the window is closed), or call handle_event() and draw()
    from your own loop.
    """

    def __init__(self, screen: pygame.Surface,
                 highscore_filename: str = "highscores.json") -> None:
        if not pygame.font.get_init():
            pygame.font.init()
        self.filename = highscore_filename
        self.scores_parser = ScoresParser(self.filename)
        self.window_width = WINDOW_PX
        self.window_height = WINDOW_PX
        self.screen: pygame.Surface
        self.screen = pygame.display.set_mode(
            (self.window_width, self.window_height))

        self.page = pygame.Surface((self.window_width, self.window_height))

    @property
    def scores(self) -> dict[str, int]:
        """Return the current scores dictionary."""
        loaded = self.scores_parser.load_scores()
        scores: dict[str, int]
        if loaded is None:
            scores = dict()
        else:
            scores = loaded.model_dump()
        return scores

    @staticmethod
    def _font(size: int) -> pygame.font.Font:
        return pygame.font.SysFont("arialblack,impact,arial", size, bold=True)

    def refresh(self) -> None:
        """Reload the scores from the file and redraw the page."""
        self._build_page()

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Return "start" on SPACE, "quit" on window close, else None."""
        if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            return "quit"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            return "start"
        return None

    def draw(self) -> None:
        """Show the menu."""
        self.refresh()
        self.screen.blit(self.page, (0, 0))
        pygame.display.flip()

    def run(self) -> bool:
        """Show the menu until SPACE (True) or window close (False)."""
        while True:
            start = time.perf_counter()
            for event in pygame.event.get():
                action = self.handle_event(event)
                if action == "start":
                    return True
                if action == "quit":
                    return False
            self.draw()
            elapsed = time.perf_counter() - start
            time.sleep(max(0, frame_duration - elapsed))

    def _build_page(self) -> None:
        """Draw the whole (static) page once."""
        page, h = self.page, self.window_height
        page.fill(BACKGROUND)

        title = self._font(int(h * 0.14)).render(TITLE, True, PACMAN_COLOR)
        page.blit(title, title.get_rect(center=(self.window_width // 2,
                                                int(h * 0.13))))

        scores_panel = pygame.Rect(0, int(h * 0.2),
                                   int(self.window_width * 0.4),
                                   int(h * 0.35))
        scores_panel.centerx = self.window_width // 2
        # Grfx.draw_rect(page, BACKGROUND, scores_panel.bottomleft,
        #                scores_panel.width, scores_panel.height)
        # Grfx.draw_rect(page, BLOCK_COLOR, scores_panel.bottomleft,
        #                3, scores_panel.height)

        heading = self._font(int(h * 0.04)).render("HIGH SCORES", True,
                                                   TEXT_COLOR)
        page.blit(heading, heading.get_rect(
            center=(scores_panel.centerx,
                    scores_panel.top + int(scores_panel.height * 0.08))))

        instructions_panel = pygame.Rect(0, int(h * 0.6),
                                         int(self.window_width * 0.9),
                                         int(h * 0.3))
        instructions_panel.centerx = self.window_width // 2
        # Grfx.draw_rect(page, BLOCK_COLOR, instructions_panel.bottomleft,
        #                3, instructions_panel.height)

        self._draw_score_rows(scores_panel)
        self._draw_instructions(instructions_panel)

        message = self._font(int(h * 0.04)).render("PRESS SPACE TO START",
                                                   True, PACMAN_COLOR)
        page.blit(message, message.get_rect(
            center=(self.window_width // 2, int(h * 0.95))))

    def _draw_instructions(self, panel: pygame.Rect) -> None:
        """Draw the instructions text in the given panel."""
        num_lines = len(INSTRUCTIONS)
        top = panel.top
        for enum, line in enumerate(INSTRUCTIONS):
            message = self._font(int(self.window_height * 0.02)).render(
                line, True, TEXT_COLOR)
            side = panel.left + int(panel.width * 0.01) \
                if enum < num_lines // 2 else panel.centerx
            self.page.blit(message, message.get_rect(
                midleft=(side, panel.top + int(panel.height * 0.2))))
            panel.top += int(panel.height * 0.07)
            if enum == num_lines // 2 - 1:
                panel.top = top

    def _draw_score_rows(self, panel: pygame.Rect) -> None:
        font = self._font(int(self.window_height * 0.034))
        top = panel.top + int(panel.height * 0.17)
        row_h = (panel.height - int(panel.height * 0.21)) / MAX_SCORES
        bullet_x = panel.left + int(panel.width * 0.08)
        rank_x = panel.left + int(panel.width * 0.13)
        name_x = panel.left + int(panel.width * 0.28)
        score_x = panel.right - int(panel.width * 0.08)
        scores = self.scores

        for i in range(MAX_SCORES):
            cy = int(top + (i + 0.5) * row_h)
            filled = i < len(scores)
            if filled:
                color = MEDALS[i] if i < len(MEDALS) else TEXT_COLOR
                Grfx.draw_circle(self.page, color, (bullet_x, cy), 7)
            else:
                color = EMPTY_COLOR
                Grfx.draw_circle(self.page, color, (bullet_x, cy), 7)

            rank = font.render(f"{i + 1}.", True, color)
            self.page.blit(rank, rank.get_rect(midleft=(rank_x, cy)))
            if filled:
                name, value = list(scores.items())[i]
                label = font.render(name, True, color)
                number = font.render(str(value), True, color)
                self.page.blit(label, label.get_rect(midleft=(name_x, cy)))
                self.page.blit(number,
                               number.get_rect(midright=(score_x, cy)))


def main() -> None:
    """Run the menu standalone for testing."""
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_PX, WINDOW_PX))
    menu = Menu(screen)
    menu.run()
    pygame.quit()


if __name__ == "__main__":
    main()
