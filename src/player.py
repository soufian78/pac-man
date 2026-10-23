class Player:
    """Represent the Pac-Man player."""

    def __init__(self, x: int, y: int, lives: int = 3) -> None:
        self.x = x
        self.y = y
        self.lives = lives
        self.score = 0

    def move(self, dx: int, dy: int) -> None:
        """Update the player's position."""
        self.x += dx
        self.y += dy

    def lose_life(self) -> None:
        """Remove one life."""
        if self.lives > 0:
            self.lives -= 1