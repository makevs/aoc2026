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

EXAMPLE = """...#..
......
F...F.
L..7..
......
...#..
"""

EXAMPLES: list[tuple[int, str, object]] = [
    (1, EXAMPLE, 290521),
    (
        1,
        """F-7
|#|
L-J""",
        50104,
    ),
    (
        1,
        """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""",
        1853455,
    ),
]


def parse(text: str):
    """Parse puzzle text and return data consumed by both parts."""
    return [line for line in text.splitlines() if line]


def part1(data):
    """Solve part one for parsed data and return its answer."""
    directions = {
        "U": (-1, 0),
        "R": (0, 1),
        "D": (1, 0),
        "L": (0, -1),
    }
    opposite = {"U": "D", "R": "L", "D": "U", "L": "R"}
    shapes = {
        "|": frozenset(("U", "D")),
        "-": frozenset(("L", "R")),
        "F": frozenset(("R", "D")),
        "7": frozenset(("L", "D")),
        "L": frozenset(("U", "R")),
        "J": frozenset(("U", "L")),
    }
    base_time = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    height = len(data)
    width = len(data[0])
    candidates = {}
    for row in range(height):
        for col in range(width):
            tile = data[row][col]
            if tile == "#":
                continue
            candidates[row, col] = {shapes[tile]} if tile in shapes else set(shapes.values())

    changed = True
    while changed:
        changed = False
        for (row, col), options in candidates.items():
            for shape in tuple(options):
                for direction, (dr, dc) in directions.items():
                    neighbor = (row + dr, col + dc)
                    points_out = direction in shape
                    if neighbor not in candidates:
                        if points_out:
                            options.remove(shape)
                            changed = True
                            break
                        continue
                    neighbor_options = candidates[neighbor]
                    if not any((opposite[direction] in other) == points_out for other in neighbor_options):
                        options.remove(shape)
                        changed = True
                        break

    total = 0
    for (row, col), options in candidates.items():
        if len(options) == 1:
            shape = next(iter(options))
            tile = next(tile for tile, dirs in shapes.items() if dirs == shape)
            total += base_time[tile] * (1 + row + 1000 * col)
    return total


def part2(data):
    """Solve part two for parsed data and return its answer."""
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
