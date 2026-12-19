from mazegenerator.mazegenerator import MazeGenerator
from typing import Any, Iterable
from collections import deque

ALL_WALLS = 15  # fully closed cell (the "42" block)


def _nearest(target: tuple[int, int],
             pool: Iterable[tuple[int, int]]) -> tuple[int, int]:
    """Return the cell of pool closest to target (Manhattan distance)."""
    return min(pool, key=lambda c: abs(c[0] - target[0])
               + abs(c[1] - target[1]))


class Maze:
    """Represent a game maze."""

    def __init__(self, seed: int, width: int, height: int) -> None:
        self.seed: int = seed
        self.width: int = width
        self.height: int = height
        self.grid: list[list[int]] = self._generate_grid()

    def reachable_cells(self, start: tuple[int, int]) -> set[tuple[int, int]]:
        """
        Return every cell reachable from start by walking through openings.
        """
        seen = {start}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                nxt = (x + dx, y + dy)
                if nxt not in seen and not self.is_wall(x, y, dx, dy):
                    seen.add(nxt)
                    queue.append(nxt)
        return seen

    def _generate_grid(self) -> Any:
        """
         -> list[list[int]]
        returns a 2D list representing the maze grid, where each element is an
        integer representing a cell in the maze.
        where each digit encodes which walls are closed:
        0 (LSB) North
        1 East
        2 South
        3 West
        The maze is generated using the mazegenerator library, with the
        specified width, height, and seed.
        """
        maze = MazeGenerator(
            (self.width, self.height), seed=self.seed)
        return maze.maze

    def get_path(self,
                 start: tuple[int, int],
                 end: tuple[int, int]) -> Any:
        """
         -> bool | str
        returns the shortest path from the start position to the end position
        in a string format, where each character is S, E, N, or W representing
        the direction of movement.
        """
        try:
            maze = MazeGenerator(
                (self.width, self.height), seed=self.seed,
                entry_cell=start, exit_cell=end)
            maze.generate()
            return maze.shortest_path
        except Exception as e:
            print(f"Error generating shortest path: {e}")
            return False

    def is_wall(self, x: int, y: int, dx: int, dy: int) -> bool:
        """Check whether a position contains a wall."""
        if not (0 <= x + dx < self.width and 0 <= y + dy < self.height):
            return True  # Out of bounds is considered a wall.

        cell = self.grid[y][x]

        if dx == 0 and dy == -1:  # North
            return bool(cell & 1)
        elif dx == 1 and dy == 0:  # East
            return bool(cell & 2)
        elif dx == 0 and dy == 1:  # South
            return bool(cell & 4)
        elif dx == -1 and dy == 0:  # West
            return bool(cell & 8)

        return False

    def walkable_cells(self) -> list[tuple[int, int]]:
        """Every cell that is not a fully closed block."""
        return [(x, y)
                for y in range(self.height)
                for x in range(self.width)
                if self.grid[y][x] != ALL_WALLS]


def main() -> None:
    """Test the Maze class."""
    # maze = MazeGenerator(
    #             (10, 10), seed=42)
    Maze(seed=42, width=10, height=10)
    # print("Maze grid:")
    # for row in maze.grid:
    #     print(row)
    # start = (0, 0)
    # end = (9, 9)
    # path = maze.get_path(start, end)
    # if path:
    #     print(f"Shortest path from {start} to {end}: {path}")
    # else:
    #     print(f"No path found from {start} to {end}.")


if __name__ == "__main__":
    main()
