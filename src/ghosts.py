class Ghost:
    """Represent a ghost."""

    def __init__(self, x: int, y: int, name: str = "ghost") -> None:
        self.x = x
        self.y = y
        self.edible = False
        self.name = name          # "blinky", "pinky", "inky", "clyde"


    def move(self, dx: int, dy: int) -> None:
        """Update the ghost's position."""
        self.x += dx
        self.y += dy
