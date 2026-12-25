import pygame


Color = tuple[int, int, int]
Coordinate = tuple[(float | int), (float | int)]


class Grfx:
    """
    Helper class for drawing shapes using pixel writes only.
    """

    @staticmethod
    def draw_rect(img: pygame.Surface, color: Color,
                  coords: Coordinate, w: int, h: int) -> None:
        """Fill a rectangle using pixel writes only."""
        x, y = int(coords[0]), int(coords[1])
        for py in range(y, y + h):
            for px in range(x, x + w):
                img.set_at((px, py), color)

    @staticmethod
    def draw_circle(img: pygame.Surface, color: Color,
                    coords: Coordinate, r: int) -> None:
        """Fill a circle using pixel writes only."""
        cx, cy = int(coords[0]), int(coords[1])
        for py in range(cy - r, cy + r + 1):
            for px in range(cx - r, cx + r + 1):
                if (px - cx) ** 2 + (py - cy) ** 2 <= r * r:
                    img.set_at((px, py), color)

    @staticmethod
    def draw_line(img: pygame.Surface, color: Color,
                  start: Coordinate, end: Coordinate) -> None:
        """Draw a line using Bresenham's algorithm."""
        x1, y1 = start
        x2, y2 = end
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy

        x1 = int(x1)
        y1 = int(y1)
        x2 = int(x2)
        y2 = int(y2)

        while True:
            img.set_at((x1, y1), color)
            if x1 == x2 and y1 == y2:
                break
            err2 = err * 2
            if err2 > -dy:
                err -= dy
                x1 += sx
            if err2 < dx:
                err += dx
                y1 += sy

    @staticmethod
    def draw_polygon(img: pygame.Surface, color: Color,
                     points: list[Coordinate]) -> None:
        """Fill a polygon using the scanline algorithm."""
        if len(points) < 3:
            return

        min_y = int(min((p[1] for p in points)))
        max_y = int(max(p[1] for p in points))

        for y in range(min_y, max_y + 1):
            intersections = []

            for i in range(len(points)):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % len(points)]

                if y1 == y2:
                    continue

                if min(y1, y2) <= y < max(y1, y2):
                    x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    intersections.append(x)

            intersections.sort()

            for i in range(0, len(intersections) - 1, 2):
                x_start = round(intersections[i])
                x_end = round(intersections[i + 1])

                for x in range(x_start, x_end + 1):
                    img.set_at((x, y), color)
