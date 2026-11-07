class Player:
    """Represent the Pac-Man player."""

    def __init__(self, x: int, y: int,
                grid: list[list[int]],
                lives: int = 3) -> None:
        self.x = x
        self.y = y
        self.grid = grid
        self.lives = lives
        self.score = 0
        self.level = 1
        # (dx, dy), update on every move/turn
        # (1, 0) = right, (0, 1) = down, (-1, 0) = left, (0, -1) = up
        self.direction: tuple[int, int] = (1, 0)

    def move(self, dx: int, dy: int) -> None:
        """
        Update the player's direction and position if no walls are in the way.
        """
        if dx == 0 and dy == 0:
            return  # no movement
        if dx == 1 and not self.grid[self.y][self.x] & 2:  # no right wall
            self.x += dx
        elif dx == -1 and not self.grid[self.y][self.x] & 8:  # no left wall
            self.x += dx
        if dy == 1 and not self.grid[self.y][self.x] & 4:  # no bottom wall
            self.y += dy
        elif dy == -1 and not self.grid[self.y][self.x] & 1:  # no top wall
            self.y += dy
        self.direction = (dx, dy)

    def lose_life(self) -> None:
        """Remove one life."""
        if self.lives > 0:
            self.lives -= 1

    def level_up(self) -> None:
        """Increase the player's level."""
        self.level += 1
