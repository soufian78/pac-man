class Collectible:
    """Represent a collectible item in the maze."""

    def __init__(
<<<<<<< HEAD
        self, x: int, y: int, points: int = 10, super_bool: bool = False
=======
        self, x: int, y: int, points: int = 10, super_bool: bool=False
>>>>>>> origin/main
    ) -> None:
        self.x = x
        self.y = y
        self.points = points
        self.collected = False
        self.super = super_bool

    def is_at(self, x: int, y: int) -> bool:
        """Check whether the collectible is at a position."""
        return self.x == x and self.y == y

    def collect(self) -> int:
        """Mark the collectible as collected and return its points."""
        if self.collected:
            return 0

        self.collected = True
        return self.points
