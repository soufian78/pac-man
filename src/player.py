
class Player:
    """Represent the Pac-Man player."""

    def __init__(self, x: int, y: int, lives: int = 3) -> None:
        self.x = x
        self.y = y
        self.lives = lives
        self.score = 0
        self.level = 1

        # Current movement direction: (dx, dy).
        # Initially, Pac-Man has no movement direction.
        self.direction = (0, 0)

    def move(self, dx: int, dy: int) -> None:
        """Update position and remember movement direction."""

        if (dx, dy) in [
            (0, -1),  # Up
            (0, 1),   # Down
            (-1, 0),  # Left
            (1, 0),   # Right
        ]:
            self.direction = (dx, dy)

        self.x += dx
        self.y += dy

    def lose_life(self) -> None:
        """Remove one life."""

        if self.lives > 0:
            self.lives -= 1
