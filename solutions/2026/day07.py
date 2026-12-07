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
)

EXAMPLE = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

EXAMPLES: list[tuple[int, str, object]] = [(1, EXAMPLE, "10185,13797")]


def parse(text: str):
    """Parse location instructions."""
    rules = []
    for line in lines(text):
        name, _, instruction = line.partition(" is ")
        if instruction.startswith("at "):
            x, y = ints(instruction)
            rules.append((name, "at", (x, y)))
        elif " from " in instruction:
            offset, _, origin = instruction.partition(" from ")
            dx, dy = ints(offset)
            rules.append((name, "from", (dx, dy, origin)))
        else:
            left, _, right = instruction.removeprefix("between ").partition(" and ")
            rules.append((name, "between", (left, right)))
    return rules


def part1(data):
    """Resolve instructions until the shovel's coordinates are known."""
    locations = {}
    pending = list(data)
    while "SHOVEL" not in locations:
        remaining = []
        progress = False
        for name, kind, values in pending:
            if name in locations:
                continue
            if kind == "at":
                locations[name] = values
            elif kind == "from" and values[2] in locations:
                dx, dy, origin = values
                x, y = locations[origin]
                locations[name] = (x + dx, y + dy)
            elif kind == "between" and values[0] in locations and values[1] in locations:
                left, right = values
                x1, y1 = locations[left]
                x2, y2 = locations[right]
                locations[name] = ((x1 + x2) // 2, (y1 + y2) // 2)
            else:
                remaining.append((name, kind, values))
            if name in locations:
                progress = True
        if not progress:
            raise ValueError("Could not resolve SHOVEL")
        pending = remaining
    x, y = locations["SHOVEL"]
    return f"{x},{y}"


def part2(data):
    """Solve part two for parsed data and return its answer."""
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
