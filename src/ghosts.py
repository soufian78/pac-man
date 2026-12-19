from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from .maze import Maze
    from .player import Player


class Ghost:
    """Represent a ghost."""

    def __init__(self, x: int, y: int, name: str = "ghost") -> None:
        self.x = x
        self.y = y
        self.edible = False
        self.name = name

        self.start = (x, y)
        self.last_move = 0
        self.flashing = False
        self.frozen = False
        self.toast = ""
        self.toast_until = 0

        self.dead = False
        self.respawn_at = 0
        # Each ghost has its own movement delay (milliseconds).
        speeds = {
            "blinky": 350,
            "pinky": 400,
            "inky": 450,
            "clyde": 500,
        }
        self.move_delay = speeds.get(name, 300)

    def move(self, dx: int, dy: int) -> None:
        """Update the ghost's position."""
        self.x += dx
        self.y += dy

    def get_valid_moves(self, maze: Maze) -> list[tuple[int, int]]:
        """Return possible movements that do not cross walls."""

        directions = [
            (0, -1),  # Up
            (0, 1),   # Down
            (-1, 0),  # Left
            (1, 0),   # Right
        ]

        valid_moves = []

        for dx, dy in directions:

            if not maze.is_wall(self.x, self.y, dx, dy):
                valid_moves.append((dx, dy))

        return valid_moves

    def find_path(self, target: tuple[int, int],
                  maze: Maze) -> list[tuple[int, int]]:
        """Find the shortest path toward a target using BFS."""

        start = (self.x, self.y)
        target_x, target_y = target

        queue = deque([start])
        visited = {start}
        parents: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

        directions = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0),
        ]

        # Explore every reachable cell.
        while queue:
            current = queue.popleft()

            x, y = current

            for dx, dy in directions:
                next_pos = (x + dx, y + dy)

                if next_pos in visited:
                    continue

                if maze.is_wall(x, y, dx, dy):
                    continue

                visited.add(next_pos)
                parents[next_pos] = current
                queue.append(next_pos)

        # Choose the reachable cell closest to the desired target.
        destination = min(
            visited,
            key=lambda pos: (
                abs(pos[0] - target_x) + abs(pos[1] - target_y)
            )
        )

        # Reconstruct the path.
        path = []
        current = destination

        while current != start:
            path.append(current)
            current = cast(tuple[int, int], parents[current])

        path.reverse()

        return path

    def chase(self, player: Player, maze: Maze,
              ghosts: list[Ghost] | None = None) -> None:
        """Move one step toward the ghost's personality target."""

        if self.edible:
            return

        if ghosts is None:
            ghosts = [self]

        target = self.get_target(player, ghosts, maze)

        path = self.find_path(target, maze)

        if not path:
            return

        next_x, next_y = path[0]

        dx = next_x - self.x
        dy = next_y - self.y

        self.move(dx, dy)

    def _distances_from(self, origin: tuple[int, int],
                        maze: Maze) -> dict[tuple[int, int], int]:
        """BFS distance (in steps) from origin to every reachable cell."""
        dist = {origin: 0}
        queue = deque([origin])
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                nxt = (x + dx, y + dy)
                if nxt not in dist and not maze.is_wall(x, y, dx, dy):
                    dist[nxt] = dist[(x, y)] + 1
                    queue.append(nxt)
        return dist

    def escape(self, player: Player, maze: Maze) -> None:
        """Step to the neighboring cell farthest from Pac-Man by path."""
        dist = self._distances_from((player.x, player.y), maze)
        best_move = None
        best = dist.get((self.x, self.y), 0)
        for dx, dy in self.get_valid_moves(maze):
            d = dist.get((self.x + dx, self.y + dy), 0)
            if d > best:
                best, best_move = d, (dx, dy)
        if best_move is not None:
            self.move(*best_move)

    def get_target(self, player: Player, ghosts: list[Ghost],
                   maze: Maze) -> tuple[int, int]:
        """Calculate the target position for each ghost."""

        dx, dy = player.direction

        # BLINKY (RED)
        # Direct chaser: targets Pac-Man's current position.
        if self.name == "blinky":
            return (player.x, player.y)

        # PINKY (PINK)
        # Ambusher: targets four cells ahead of Pac-Man.
        if self.name == "pinky":
            target_x = player.x + (dx * 4)
            target_y = player.y + (dy * 4)

            return (target_x, target_y)

        # INKY (CYAN)
        # Uses a point two cells ahead of Pac-Man.
        # Then doubles the vector from Blinky to that point.
        if self.name == "inky":
            blinky = next(
                (ghost for ghost in ghosts
                 if ghost.name == "blinky"),
                None
            )

            if blinky is None:
                return (player.x, player.y)

            # Calculate the point two cells ahead.
            point_x = player.x + (dx * 2)
            point_y = player.y + (dy * 2)

            # Double the vector from Blinky to that point.
            target_x = point_x + (point_x - blinky.x)
            target_y = point_y + (point_y - blinky.y)

            return (target_x, target_y)

        # CLYDE (ORANGE)
        # Chases when far away.
        # Retreats to the bottom-left corner when close.
        if self.name == "clyde":
            distance = (
                abs(self.x - player.x)
                + abs(self.y - player.y)
            )

            if distance > 4:
                return (player.x, player.y)

            return (1, len(maze.grid) - 2)

        # Unknown ghosts behave like Blinky.
        return (player.x, player.y)
