"""Starting point for an Advent of Code solution."""

from fractions import Fraction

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

EXAMPLES: list[tuple[int, str, object]] = [
    (1, EXAMPLE, "10185,13797"),
    (2, "X is at 10185,13797\n", "10185,13797"),
]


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


def resolve(data, target):
    """Find the target's coordinates by solving the rules as linear equations.

    Every rule is linear in the unknown coordinates ("at": P = c, "from":
    P - O = d, "between": 2P - L - R = 0). The real input defines some
    locations only implicitly (e.g. QTCBFF appears only as an origin), so plain
    forward propagation gets stuck; Gauss-Jordan elimination per axis, with
    exact fractions, finds every coordinate the rules determine.
    """
    coords = []
    for axis in (0, 1):
        pivots = {}  # pivot variable -> (row coefficients, constant), pivot coef 1
        for name, kind, values in data:
            if kind == "at":
                row, const = {name: Fraction(1)}, Fraction(values[axis])
            elif kind == "from":
                origin = values[2]
                row, const = {name: Fraction(1)}, Fraction(values[axis])
                row[origin] = row.get(origin, 0) - 1
            else:
                left, right = values
                row, const = {name: Fraction(2)}, Fraction(0)
                for other in (left, right):
                    row[other] = row.get(other, 0) - 1
            # Reduce the new row by existing pivots.
            for var in [v for v in row if v in pivots]:
                factor = row.pop(var, 0)
                if not factor:
                    continue
                prow, pconst = pivots[var]
                for v, c in prow.items():
                    if v != var:
                        row[v] = row.get(v, 0) + factor * -c
                const -= factor * pconst
            row = {v: c for v, c in row.items() if c}
            if not row:
                continue  # redundant (assume consistent)
            var = next(iter(row))
            scale = Fraction(row[var])
            row = {v: c / scale for v, c in row.items()}
            const /= scale
            # Eliminate the new pivot from existing rows.
            for other, (orow, oconst) in pivots.items():
                factor = orow.get(var)
                if factor:
                    for v, c in row.items():
                        orow[v] = orow.get(v, 0) - factor * c
                    pivots[other] = ({v: c for v, c in orow.items() if c}, oconst - factor * const)
            pivots[var] = (row, const)
        if target not in pivots or len(pivots[target][0]) != 1:
            raise ValueError(f"{target} is not determined by the rules")
        value = pivots[target][1]
        if value.denominator != 1:
            raise ValueError(f"{target} has non-integer coordinate {value}")
        coords.append(int(value))
    return tuple(coords)


def part1(data):
    """Resolve the shovel's coordinates."""
    x, y = resolve(data, "SHOVEL")
    return f"{x},{y}"


def part2(data):
    """Resolve the buried barrel's X coordinates."""
    x, y = resolve(data, "X")
    return f"{x},{y}"


if __name__ == "__main__":
    for number, text, expected in EXAMPLES:
        solve = part1 if number == 1 else part2
        print(f"part {number}:", solve(parse(text)), "expected", expected)
