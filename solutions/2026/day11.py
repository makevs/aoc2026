"""Starting point for an Advent of Code solution."""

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
    example_block,
)

EXAMPLE = example_block(2026, 11, 1)

EXAMPLES: list[tuple[int, str, object]] = [
    (1, example_block(2026, 11, 1), 3545),
]


def parse(text: str):
    """Parse instructions as operation, value, and optional condition."""
    import re

    program = []
    for line in text.splitlines():
        match = re.fullmatch(
            r"acc = (?:acc \+ ([-+]?[0-9]+)|([-+]?[0-9]+) - acc)(?: if acc ([<>]) ([-+]?[0-9]+))?",
            line,
        )
        if match is None:
            raise ValueError(f"invalid instruction: {line}")
        addition, subtraction, operator, threshold = match.groups()
        if addition is not None:
            value = int(addition)
            reverse = False
        else:
            value = int(subtraction)
            reverse = True
        condition = None if operator is None else (operator, int(threshold))
        program.append((reverse, value, condition))
    return program


def part1(data):
    """Solve part one for parsed data and return its answer."""
    acc = 2026
    for reverse, value, condition in data:
        if condition is not None:
            operator, threshold = condition
            if operator == "<" and not acc < threshold:
                continue
            if operator == ">" and not acc > threshold:
                continue
        acc = value - acc if reverse else acc + value
    return acc


def part2(data):
    """Solve part two for parsed data and return its answer."""
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
