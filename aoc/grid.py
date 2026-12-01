"""Two-dimensional grid helpers; points are ``(row, column)``."""

from collections.abc import Iterator
from typing import Generic, TypeVar

Point = tuple[int, int]
UP: Point = (-1, 0)
RIGHT: Point = (0, 1)
DOWN: Point = (1, 0)
LEFT: Point = (0, -1)
DIRS4 = (UP, RIGHT, DOWN, LEFT)
DIRS8 = tuple((r, c) for r in (-1, 0, 1) for c in (-1, 0, 1) if (r, c) != (0, 0))
T = TypeVar("T")


def turn_left(direction: Point) -> Point:
    """Return the direction 90 degrees left of ``direction``."""
    return (-direction[1], direction[0])


def turn_right(direction: Point) -> Point:
    """Return the direction 90 degrees right of ``direction``."""
    return (direction[1], -direction[0])


def manhattan(a: Point, b: Point = (0, 0)) -> int:
    """Return the Manhattan distance between two points."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Grid(Generic[T]):
    """A rectangular grid backed by rows of values."""

    def __init__(self, rows: list[list[T]] | list[str]):
        """Store rows, requiring every row to have the same length."""
        self._rows = [list(row) for row in rows]
        self._rows_count = len(self._rows)
        self._cols_count = len(self._rows[0]) if self._rows else 0
        if any(len(row) != self._cols_count for row in self._rows):
            raise ValueError("grid rows must have equal length")

    @property
    def rows(self) -> int:
        """Return the number of rows."""
        return self._rows_count

    @property
    def cols(self) -> int:
        """Return the number of columns."""
        return self._cols_count

    def __getitem__(self, point: Point) -> T:
        """Return the value at ``point``."""
        return self._rows[point[0]][point[1]]

    def __setitem__(self, point: Point, value: T) -> None:
        """Set the value at ``point``."""
        self._rows[point[0]][point[1]] = value

    def __contains__(self, point: object) -> bool:
        """Return whether a point lies within the grid bounds."""
        return (
            isinstance(point, tuple)
            and len(point) == 2
            and all(isinstance(value, int) for value in point)
            and self.in_bounds(point)
        )

    def get(self, point: Point, default: T | None = None) -> T | None:
        """Return a point's value, or ``default`` if it is out of bounds."""
        return self[point] if self.in_bounds(point) else default

    def in_bounds(self, point: Point) -> bool:
        """Return whether ``point`` is inside the grid."""
        return 0 <= point[0] < self.rows and 0 <= point[1] < self.cols

    def _neighbors(self, point: Point, directions: tuple[Point, ...]) -> Iterator[Point]:
        for direction in directions:
            neighbor = (point[0] + direction[0], point[1] + direction[1])
            if self.in_bounds(neighbor):
                yield neighbor

    def neighbors4(self, point: Point) -> Iterator[Point]:
        """Yield in-bounds neighbors in clockwise up, right, down, left order."""
        return self._neighbors(point, DIRS4)

    def neighbors8(self, point: Point) -> Iterator[Point]:
        """Yield all in-bounds neighbors in ``DIRS8`` order."""
        return self._neighbors(point, DIRS8)

    def find_all(self, value: T) -> list[Point]:
        """Return all points containing ``value``."""
        return [point for point, item in self.items() if item == value]

    def find(self, value: T) -> Point | None:
        """Return the first point containing ``value``, or ``None``."""
        return next(iter(self.find_all(value)), None)

    def items(self) -> Iterator[tuple[Point, T]]:
        """Yield point/value pairs in row-major order."""
        return (((r, c), self._rows[r][c]) for r in range(self.rows) for c in range(self.cols))

    def copy(self) -> "Grid[T]":
        """Return an independent shallow copy of the grid."""
        return Grid([row[:] for row in self._rows])

    @classmethod
    def from_text(cls, text: str) -> "Grid[str]":
        """Build a grid from newline-separated text, trimming trailing newlines."""
        return cls(text.rstrip("\n").splitlines())

    def transpose(self) -> "Grid[T]":
        """Return a transposed copy of the grid."""
        return Grid([[self._rows[r][c] for r in range(self.rows)] for c in range(self.cols)])

    def rotate(self) -> "Grid[T]":
        """Return a copy rotated 90 degrees clockwise."""
        return Grid([list(row) for row in zip(*self._rows[::-1])])

    def __str__(self) -> str:
        """Return rows joined by newlines."""
        return "\n".join("".join(map(str, row)) for row in self._rows)


def sparse_grid(text: str, ignore: str = ".") -> dict[Point, str]:
    """Return non-ignored characters as a point-to-character mapping."""
    return {(r, c): ch for r, line in enumerate(text.rstrip("\n").splitlines()) for c, ch in enumerate(line) if ch != ignore}
