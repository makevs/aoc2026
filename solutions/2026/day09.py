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
    (
        2,
        """...#..
......
F...F.
L..7..
......
...#..""",
        662985,
    ),
    (
        2,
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
        2663193,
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
    directions = ((-1, 0), (0, 1), (1, 0), (0, -1))
    opposites = (2, 3, 0, 1)
    shape_dirs = {
        "|": (0, 2),
        "-": (1, 3),
        "F": (1, 2),
        "7": (2, 3),
        "L": (0, 1),
        "J": (0, 3),
    }
    bases = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    height, width = len(data), len(data[0])
    cells = [(r, c) for r in range(height) for c in range(width) if data[r][c] != "#"]
    index = {cell: i for i, cell in enumerate(cells)}
    neighbors = []
    options = []
    for r, c in cells:
        adjacent = []
        for d, (dr, dc) in enumerate(directions):
            adjacent.append(index.get((r + dr, c + dc), -1))
        neighbors.append(adjacent)
        tile = data[r][c]
        allowed = []
        fixed = set(shape_dirs[tile]) if tile in shape_dirs else None
        for mask in range(16):
            if mask.bit_count() != 2:
                continue
            if fixed is not None and {d for d in range(4) if mask >> d & 1} != fixed:
                continue
            if any(mask >> d & 1 and adjacent[d] < 0 for d in range(4)):
                continue
            allowed.append(mask)
        options.append(allowed)

    def propagate(opts):
        while True:
            changed = False
            for i, masks in enumerate(opts):
                kept = [
                    m
                    for m in masks
                    if all(
                        any(
                            bool(m >> d & 1) == bool(nm >> opposites[d] & 1)
                            for nm in opts[j]
                        )
                        if j >= 0
                        else not (m >> d & 1)
                        for d, j in enumerate(neighbors[i])
                    )
                ]
                if len(kept) != len(masks):
                    opts[i] = kept
                    changed = True
                if not kept:
                    return False
            for i, masks in enumerate(opts):
                for d, j in enumerate(neighbors[i]):
                    if j < 0:
                        continue
                    if all(m >> d & 1 for m in masks):
                        kept = [m for m in opts[j] if m >> opposites[d] & 1]
                        if len(kept) != len(opts[j]):
                            opts[j] = kept
                            changed = True
                        if not kept:
                            return False
                    if all(not (m >> d & 1) for m in masks):
                        kept = [m for m in opts[j] if not (m >> opposites[d] & 1)]
                        if len(kept) != len(opts[j]):
                            opts[j] = kept
                            changed = True
                        if not kept:
                            return False
            forced = [[] for _ in cells]
            for i, masks in enumerate(opts):
                for d, j in enumerate(neighbors[i]):
                    if j >= 0 and i < j and all(m >> d & 1 for m in masks):
                        forced[i].append(j)
                        forced[j].append(i)

            component = [-1] * len(cells)
            component_sizes = []
            component_closed = []
            for start in range(len(cells)):
                if component[start] >= 0:
                    continue
                component_id = len(component_sizes)
                stack = [start]
                component[start] = component_id
                size = 0
                closed = True
                while stack:
                    current = stack.pop()
                    size += 1
                    if len(forced[current]) < 2:
                        closed = False
                    for neighbor in forced[current]:
                        if component[neighbor] < 0:
                            component[neighbor] = component_id
                            stack.append(neighbor)
                component_sizes.append(size)
                component_closed.append(closed)

            if any(
                closed and size != len(cells)
                for size, closed in zip(component_sizes, component_closed)
            ):
                return False

            for i, masks in enumerate(opts):
                for d, j in enumerate(neighbors[i]):
                    if j < 0 or i >= j or component[i] != component[j]:
                        continue
                    if all(m >> d & 1 for m in masks):
                        continue
                    component_id = component[i]
                    if component_sizes[component_id] == len(cells):
                        continue
                    kept = [m for m in masks if not (m >> d & 1)]
                    if len(kept) != len(masks):
                        opts[i] = kept
                        changed = True
                        if not kept:
                            return False
            if not changed:
                return True

    def search(opts):
        if not propagate(opts):
            return None
        unresolved = [i for i, masks in enumerate(opts) if len(masks) > 1]
        if not unresolved:
            selected = [masks[0] for masks in opts]
            start = 0
            seen = {start}
            stack = [start]
            while stack:
                i = stack.pop()
                for d, j in enumerate(neighbors[i]):
                    if j >= 0 and selected[i] >> d & 1 and j not in seen:
                        seen.add(j)
                        stack.append(j)
            return selected if len(seen) == len(cells) else None
        i = min(unresolved, key=lambda cell: len(opts[cell]))
        for mask in opts[i]:
            branch = [masks.copy() for masks in opts]
            branch[i] = [mask]
            result = search(branch)
            if result is not None:
                return result
        return None

    solution = search(options)
    total = 0
    for (r, c), mask in zip(cells, solution):
        tile = next(tile for tile, dirs in shape_dirs.items() if sum(1 << d for d in dirs) == mask)
        total += bases[tile] * (1 + r + 1000 * c)
    return total


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
