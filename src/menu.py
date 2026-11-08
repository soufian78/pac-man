"""Simple static main menu: title, high scores and a start message."""

from __future__ import annotations

import json

import pygame

from .renderer import BACKGROUND, BLOCK_COLOR, PACMAN_COLOR, TEXT_COLOR

TITLE = "PAC-MAN"
MESSAGE = "PRESS SPACE TO START"
MAX_SCORES = 10
MAX_NAME_LEN = 10
FPS = 30

PANEL_BG = (12, 12, 36)
EMPTY_COLOR = (80, 80, 100)
MEDALS = [(255, 215, 0), (200, 200, 215), (205, 127, 50)]  # top 3


def load_scores(filename: str) -> list[tuple[str, int]]:
    """Read the high scores file and return the 10 best (name, score).

    Expected content: [{"name": "AAA", "score": 100}, ...]
    A missing file simply means no scores yet. Unreadable or invalid files
    print a warning and give an empty list. Bad entries are skipped.
    """
    try:
        with open(filename, encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:  # I/O error, bad JSON or encoding
        print(f"Warning: cannot read high scores '{filename}': {error}")
        return []

    if not isinstance(data, list):
        print(f"Warning: '{filename}' must contain a list of scores.")
        return []

    scores: list[tuple[str, int]] = []
    for item in data:
        try:
            scores.append((str(item["name"])[:MAX_NAME_LEN],
                           int(item["score"])))
        except (KeyError, TypeError, ValueError):
            continue
    scores.sort(key=lambda entry: entry[1], reverse=True)
    return scores[:MAX_SCORES]


def _font(size: int) -> pygame.font.Font:
    return pygame.font.SysFont("arialblack,impact,arial", size, bold=True)


class Menu:
    """
    Static main menu: large yellow title, the 10 best high scores read from
    a JSON file (hollow bullets for empty slots) and a start message.

    Use run() for a blocking loop that returns True when SPACE is pressed
    (False if the window is closed), or call handle_event() and draw()
    from your own loop.
    """

    def __init__(self, screen: pygame.Surface,
                 highscore_filename: str = "highscores.json") -> None:
        if not pygame.font.get_init():
            pygame.font.init()
        self.screen = screen
        self.filename = highscore_filename
        self.width, self.height = screen.get_size()
        self.page = pygame.Surface((self.width, self.height))
        self.refresh()

    def refresh(self) -> None:
        """Reload the scores from the file and redraw the page."""
        self.scores = load_scores(self.filename)
        self._build_page()

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Return "start" on SPACE, "quit" on window close, else None."""
        if event.type == pygame.QUIT:
            return "quit"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            return "start"
        return None

    def draw(self) -> None:
        """Show the menu."""
        self.screen.blit(self.page, (0, 0))
        pygame.display.flip()

    def run(self) -> bool:
        """Show the menu until SPACE (True) or window close (False)."""
        clock = pygame.time.Clock()
        while True:
            for event in pygame.event.get():
                action = self.handle_event(event)
                if action == "start":
                    return True
                if action == "quit":
                    return False
            self.draw()
            clock.tick(FPS)

    # ------------------------------------------------------------ page

    def _build_page(self) -> None:
        """Draw the whole (static) page once."""
        page, h = self.page, self.height
        page.fill(BACKGROUND)

        title = _font(int(h * 0.14)).render(TITLE, True, PACMAN_COLOR)
        page.blit(title, title.get_rect(center=(self.width // 2,
                                                int(h * 0.13))))

        panel = pygame.Rect(0, int(h * 0.27), int(self.width * 0.6),
                            int(h * 0.55))
        panel.centerx = self.width // 2
        pygame.draw.rect(page, PANEL_BG, panel, border_radius=14)
        pygame.draw.rect(page, BLOCK_COLOR, panel, width=3, border_radius=14)

        heading = _font(int(h * 0.04)).render("HIGH SCORES", True,
                                              TEXT_COLOR)
        page.blit(heading, heading.get_rect(
            center=(panel.centerx, panel.top + int(panel.height * 0.08))))

        self._draw_rows(panel)

        message = _font(int(h * 0.04)).render(MESSAGE, True, PACMAN_COLOR)
        page.blit(message, message.get_rect(
            center=(self.width // 2, int(h * 0.92))))

    def _draw_rows(self, panel: pygame.Rect) -> None:
        font = _font(int(self.height * 0.034))
        top = panel.top + int(panel.height * 0.17)
        row_h = (panel.height - int(panel.height * 0.21)) / MAX_SCORES
        bullet_x = panel.left + int(panel.width * 0.08)
        rank_x = panel.left + int(panel.width * 0.13)
        name_x = panel.left + int(panel.width * 0.28)
        score_x = panel.right - int(panel.width * 0.08)

        for i in range(MAX_SCORES):
            cy = int(top + (i + 0.5) * row_h)
            filled = i < len(self.scores)
            if filled:
                color = MEDALS[i] if i < len(MEDALS) else TEXT_COLOR
                pygame.draw.circle(self.page, color, (bullet_x, cy), 7)
            else:
                color = EMPTY_COLOR
                pygame.draw.circle(self.page, color, (bullet_x, cy), 7, 2)

            rank = font.render(f"{i + 1}.", True, color)
            self.page.blit(rank, rank.get_rect(midleft=(rank_x, cy)))
            if filled:
                name, value = self.scores[i]
                label = font.render(name, True, color)
                number = font.render(str(value), True, color)
                self.page.blit(label, label.get_rect(midleft=(name_x, cy)))
                self.page.blit(number,
                               number.get_rect(midright=(score_x, cy)))


def main() -> None:
    """Run the menu standalone for testing."""
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    menu = Menu(screen)
    menu.run()
    pygame.quit()

if __name__ == "__main__":
    main()
