"""Small general-purpose helpers."""

import time
from collections import Counter
from contextlib import ContextDecorator
from functools import cache
from itertools import chain, islice, pairwise
from collections.abc import Iterable, Iterator
from typing import Any

memoize = cache


class timer(ContextDecorator):
    """Context manager recording elapsed wall-clock seconds in ``elapsed``."""

    def __enter__(self) -> "timer":
        """Start timing and return this context manager."""
        self.start = time.perf_counter()
        return self

    def __exit__(self, *args: Any) -> None:
        """Stop timing and return ``None`` so exceptions propagate."""
        self.elapsed = time.perf_counter() - self.start


def sliding_window(iterable: Iterable, size: int) -> Iterator[tuple]:
    """Yield overlapping tuples of ``size`` values."""
    iterator = iter(iterable)
    window = tuple(islice(iterator, size))
    if len(window) == size:
        yield window
        for value in iterator:
            window = window[1:] + (value,)
            yield window


def flatten(values: Iterable[Iterable]) -> list:
    """Flatten one level of nested iterables into a list."""
    return list(chain.from_iterable(values))


def counter_most_common(values: Iterable, n: int | None = None) -> list[tuple[Any, int]]:
    """Return values and counts ordered by descending frequency."""
    return Counter(values).most_common(n)


def print_grid(points: Iterable[tuple[int, int]]) -> None:
    """Print a point set as a minimal ``#``/``.`` rectangular grid."""
    points = list(points)
    if not points:
        print()
        return
    rows = [point[0] for point in points]
    columns = [point[1] for point in points]
    point_set = set(points)
    print("\n".join("".join("#" if (row, column) in point_set else "." for column in range(min(columns), max(columns) + 1)) for row in range(min(rows), max(rows) + 1)))


def sign(value: int) -> int:
    """Return -1, 0, or 1 according to the sign of ``value``."""
    return (value > 0) - (value < 0)
