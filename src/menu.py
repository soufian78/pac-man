"""Simple keyboard-driven menu."""

from __future__ import annotations


class Menu:
    """A vertical list of options with one selected."""

    def __init__(self, title: str, options: list[str]) -> None:
        """Create a menu with a title and its option labels."""
        self.title = title
        self.options = options
        self.selected = 0
        

    def move(self, step: int) -> None:
        """Move the selection by step (-1 up, +1 down), wrapping around."""
        self.selected = (self.selected + step) % len(self.options)

    @property
    def current(self) -> str:
        """Label of the selected option."""
        return self.options[self.selected]