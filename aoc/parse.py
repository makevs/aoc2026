"""Common text parsing functions."""

import re
from collections.abc import Iterable, Iterator
from .grid import Grid

_INT = re.compile(r"[-+]?\d+")
_FLOAT = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?")


def ints(text: str) -> list[int]:
    """Return signed integers; ``3-4`` is parsed as ``[3, -4]``."""
    return [int(value) for value in _INT.findall(text)]


def uints(text: str) -> list[int]:
    """Return all unsigned integer substrings."""
    return [int(value) for value in re.findall(r"\d+", text)]


def floats(text: str) -> list[float]:
    """Return signed decimal numbers found in ``text``."""
    return [float(value) for value in _FLOAT.findall(text)]


def lines(text: str) -> list[str]:
    """Return lines, ignoring trailing newline characters."""
    return text.rstrip("\n").splitlines()


def paragraphs(text: str) -> list[str]:
    """Return non-empty paragraphs separated by blank lines."""
    return [paragraph for paragraph in re.split(r"\n\s*\n", text.strip()) if paragraph]


def words(text: str) -> list[str]:
    """Return whitespace-separated words."""
    return text.split()


def grid(text: str) -> Grid[str]:
    """Return a character grid parsed from newline-separated text."""
    return Grid(lines(text))


def chunks(values: Iterable, size: int) -> Iterator[list]:
    """Yield consecutive lists of up to ``size`` values."""
    if size <= 0:
        raise ValueError("chunk size must be positive")
    chunk = []
    for value in values:
        chunk.append(value)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk
