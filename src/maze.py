class Maze:
    """Represent a game maze."""

    def __init__(self, grid: list[list[str]]) -> None:
        self.grid = grid

    def is_wall(self, x: int, y: int) -> bool:
        """Check whether a position contains a wall."""
        if y < 0 or y >= len(self.grid):
            return True

        if x < 0 or x >= len(self.grid[y]):
            return True

        return self.grid[y][x] == "#"