"""Solution for Advent of Code 2026, day 1."""

from collections import Counter

from aoc import (
    DIRS4,
    DIRS8,
    Grid,
    astar,
    bfs,
    chunks,
    crt,
    dijkstra,
    find_cycle,
    grid,
    ints,
    lines,
    manhattan,
    paragraphs,
    shoelace_area,
    shoelace_area2,
)

EXAMPLE = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def parse(text: str):
    """Parse puzzle text and return data consumed by both parts."""
    return ints(text)


def part1(data):
    """Solve part one for parsed data and return its answer."""
    most_common = Counter(data).most_common(3)
    result = 1
    for identifier, _ in most_common:
        result *= identifier
    return result


def part2(data):
    """Solve part two for parsed data and return its answer."""
    least_common = Counter(data).most_common()[:-4:-1]
    result = 1
    for identifier, _ in least_common:
        result *= identifier
    return result


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
