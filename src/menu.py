"""Main menu, highscores page, instructions page and pause menu."""

from __future__ import annotations

import math
from functools import lru_cache

import pygame

from .highscore import MAX_SCORES, ScoresParser
from .renderer import (
    BACKGROUND, BLOCK_COLOR, EDIBLE_COLOR, GHOST_COLORS, PACMAN_COLOR,
    TEXT_COLOR,
)

Color = tuple[int, int, int]

MAIN_OPTIONS = ["Start Game", "View Highscores", "Instructions", "Exit"]
PAUSE_OPTIONS = ["Resume", "Return to Main Menu"]
MEDALS: list[Color] = [(255, 215, 0), (200, 200, 215), (205, 127, 50)]
EMPTY_COLOR: Color = (80, 80, 100)

INSTRUCTIONS: list[tuple[str, list[str]]] = [
    ("CONTROLS", [
        "Arrows / WASD: move",
        "P or ESC: pause",
        "ENTER: confirm",
    ]),
    ("RULES", [
        "Eat every pacgum to clear the level",
        "Super-pacgums (corners) make ghosts edible",
        "Eaten ghosts come back after 5 seconds",
        "A ghost touching you costs one life",
        "The timer starts at your first move",
        "Time runs out: game over",
        "Ghosts get faster each level",
    ]),
    ("CHEAT MODE (press F1 first)", [
        "F2 invincible    F3 skip level",
        "F4 or F: freeze ghosts",
        "F5 +1 life       F6 fast player",
    ]),
]


@lru_cache(maxsize=None)
def _font(size: int) -> pygame.font.Font:
    """Return a cached bold font of the given pixel size."""
    return pygame.font.SysFont("arialblack,impact,arial", size, bold=True)


def _blit(surface: pygame.Surface, text: str, size: int, color: Color,
          **anchor: tuple[int, int]) -> None:
    """Render text and place it with a rect keyword (center=, midleft=...)."""
    label = _font(size).render(text, True, color)
    surface.blit(label, label.get_rect(**anchor))


def _draw_pacman(surface: pygame.Surface, cx: int, cy: int, r: int,
                 mouth: float) -> None:
    """Draw Pac-Man facing right; mouth is the half opening in radians."""
    points: list[tuple[float, float]] = [(cx, cy)]
    start, end = mouth, 2 * math.pi - mouth
    for i in range(21):
        angle = start + (end - start) * i / 20
        points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    pygame.draw.polygon(surface, PACMAN_COLOR, points)


def _draw_ghost(surface: pygame.Surface, cx: int, cy: int, r: int,
                color: Color) -> None:
    """Draw a simple ghost: round head, square body and eyes."""
    pygame.draw.circle(surface, color, (cx, cy), r)
    pygame.draw.rect(surface, color, (cx - r, cy, 2 * r, r))
    for sign in (-1, 1):
        eye = (cx + sign * r // 2, cy - r // 4)
        pygame.draw.circle(surface, TEXT_COLOR, eye, max(2, r // 3))
        pygame.draw.circle(surface, EDIBLE_COLOR,
                           (eye[0] + r // 8, eye[1]), max(1, r // 6))


class OptionList:
    """A vertical list of options with one selected."""

    def __init__(self, options: list[str]) -> None:
        """Create the list with the first option selected."""
        self.options = options
        self.selected = 0

    def handle_key(self, key: int) -> str | None:
        """Move the selection; return the chosen option on ENTER/SPACE."""
        if key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.options)
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.options)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return self.options[self.selected]
        return None

    def draw(self, surface: pygame.Surface, top: float, step: float,
             size: int) -> None:
        """Draw the options centered; the selected one is highlighted."""
        center_x = surface.get_width() // 2
        for i, option in enumerate(self.options):
            selected = i == self.selected
            _blit(surface, f"> {option} <" if selected else option, size,
                  PACMAN_COLOR if selected else TEXT_COLOR,
                  center=(center_x, int(top + i * step)))


class Menu:
    """Main menu with a highscores page and an instructions page."""

    def __init__(self, screen: pygame.Surface, scores: ScoresParser) -> None:
        """Use the game's screen and its (shared) highscores parser."""
        self.screen = screen
        self.scores = scores
        self.options = OptionList(MAIN_OPTIONS)
        self.page = "main"   # main, highscores or instructions

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Return "start" or "quit" when the player chose it, else None."""
        if event.type == pygame.QUIT:
            return "quit"
        if event.type != pygame.KEYDOWN:
            return None
        if self.page != "main":
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN,
                             pygame.K_SPACE, pygame.K_BACKSPACE):
                self.page = "main"
            return None
        if event.key == pygame.K_ESCAPE:
            return "quit"
        choice = self.options.handle_key(event.key)
        if choice == "Start Game":
            return "start"
        if choice == "Exit":
            return "quit"
        if choice == "View Highscores":
            self.page = "highscores"
        elif choice == "Instructions":
            self.page = "instructions"
        return None

    def draw(self) -> None:
        """Draw the current page."""
        w, h = self.screen.get_size()
        self.screen.fill(BACKGROUND)
        if self.page == "main":
            _blit(self.screen, "PAC-MAN", int(h * 0.13), PACMAN_COLOR,
                  center=(w // 2, int(h * 0.14)))
            self._draw_scene()
            self.options.draw(self.screen, h * 0.45, h * 0.1, int(h * 0.05))
            hint = "UP / DOWN to choose, ENTER to confirm"
        else:
            heading = ("HIGH SCORES" if self.page == "highscores"
                       else "INSTRUCTIONS")
            _blit(self.screen, heading, int(h * 0.1), PACMAN_COLOR,
                  center=(w // 2, int(h * 0.12)))
            if self.page == "highscores":
                self._draw_highscores()
            else:
                self._draw_instructions()
            hint = "ESC: back"
        _blit(self.screen, hint, int(h * 0.025), TEXT_COLOR,
              center=(w // 2, int(h * 0.95)))
        pygame.display.flip()

    def _draw_scene(self) -> None:
        """Pac-Man chasing four ghosts across the screen."""
        w, h = self.screen.get_size()
        r = int(h * 0.035)
        cy = int(h * 0.27)
        ticks = pygame.time.get_ticks()
        x = (ticks * 0.2) % (w + 12 * r) - 6 * r
        mouth = 0.05 + 0.5 * abs(math.sin(ticks / 100))
        _draw_pacman(self.screen, int(x), cy, r, mouth)
        for i, color in enumerate(GHOST_COLORS.values(), start=1):
            _draw_ghost(self.screen, int(x - i * 2.6 * r), cy, r, color)

    def _draw_highscores(self) -> None:
        """Draw the top-10 table, with hollow bullets for empty slots."""
        w, h = self.screen.get_size()
        panel = pygame.Rect(0, int(h * 0.22), int(w * 0.5), int(h * 0.66))
        panel.centerx = w // 2
        pygame.draw.rect(self.screen, BLOCK_COLOR, panel, width=3)
        entries = list((self.scores.scores.model_extra or {}).items())
        row_h = panel.height / MAX_SCORES
        size = int(h * 0.035)
        for i in range(MAX_SCORES):
            cy = int(panel.top + (i + 0.5) * row_h)
            filled = i < len(entries)
            if not filled:
                color = EMPTY_COLOR
            elif i < len(MEDALS):
                color = MEDALS[i]
            else:
                color = TEXT_COLOR
            pygame.draw.circle(self.screen, color,
                               (panel.left + int(panel.width * 0.08), cy),
                               7, 0 if filled else 2)
            _blit(self.screen, f"{i + 1}.", size, color,
                  midleft=(panel.left + int(panel.width * 0.14), cy))
            if filled:
                name, value = entries[i]
                _blit(self.screen, name, size, color,
                      midleft=(panel.left + int(panel.width * 0.3), cy))
                _blit(self.screen, str(value), size, color,
                      midright=(panel.right - int(panel.width * 0.08), cy))

    def _draw_instructions(self) -> None:
        """Draw the controls, rules and cheat keys."""
        w, h = self.screen.get_size()
        y = h * 0.22
        step = h * 0.034
        for title, lines in INSTRUCTIONS:
            _blit(self.screen, title, int(h * 0.03), PACMAN_COLOR,
                  midleft=(int(w * 0.18), int(y)))
            y += step
            for line in lines:
                _blit(self.screen, line, int(h * 0.026), TEXT_COLOR,
                      midleft=(int(w * 0.22), int(y)))
                y += step
            y += step * 0.6


class PauseMenu:
    """Pause overlay: Resume or return to the main menu."""

    def __init__(self, screen: pygame.Surface) -> None:
        """Draw on the game's screen."""
        self.screen = screen
        self.options = OptionList(PAUSE_OPTIONS)

    def open(self) -> None:
        """Select the first option again when the game gets paused."""
        self.options.selected = 0

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Return "resume" or "menu" when chosen, else None."""
        if event.type != pygame.KEYDOWN:
            return None
        if event.key in (pygame.K_ESCAPE, pygame.K_p):
            return "resume"
        choice = self.options.handle_key(event.key)
        if choice == "Resume":
            return "resume"
        if choice == "Return to Main Menu":
            return "menu"
        return None
    def _leave_end_screen(self) -> None:
        """Clear the name prompt and return to the main menu."""
        self.name_buffer = ""
        self.name_message = ""
        self.menu.page = "main"
        self.view = "menu"
    def draw(self) -> None:
        """Dim the frame and draw the options (no flip: render() does it)."""
        w, h = self.screen.get_size()
        veil = pygame.Surface((w, h), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 180))
        self.screen.blit(veil, (0, 0))
        _blit(self.screen, "PAUSED", int(h * 0.1), PACMAN_COLOR,
              center=(w // 2, int(h * 0.35)))
        self.options.draw(self.screen, h * 0.5, h * 0.08, int(h * 0.045))


def main() -> None:
    """Show the menu on its own for a quick visual test."""
    pygame.init()
    screen = pygame.display.set_mode((800, 800))
    menu = Menu(screen, ScoresParser())
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if menu.handle_event(event) in ("start", "quit"):
                running = False
        menu.draw()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()