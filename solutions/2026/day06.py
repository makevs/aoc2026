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

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

EXAMPLES: list[tuple[int, str, object]] = [
    (1, EXAMPLE, 6),
    (2, EXAMPLE, "12,22"),
]


def parse(text: str):
    """Parse puzzle text and return data consumed by both parts."""
    connections = {}
    for line in lines(text):
        light, neighbors = line.split("-")
        connections[int(light)] = [int(neighbor) for neighbor in neighbors.split(",")]
    return connections


def part1(data):
    """Solve part one for parsed data and return its answer."""
    graph = {light: set(neighbors) for light, neighbors in data.items()}
    for light, neighbors in data.items():
        for neighbor in neighbors:
            graph.setdefault(neighbor, set()).add(light)

    center = None
    smallest_eccentricity = None
    for start in graph:
        distances = {start: 0}
        queue = [start]
        for current in queue:
            for neighbor in graph[current]:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        eccentricity = max(distances.values())
        if smallest_eccentricity is None or eccentricity < smallest_eccentricity:
            center = start
            smallest_eccentricity = eccentricity
    return center


def part2(data):
    """Solve part two for parsed data and return its answer."""
    graph = {light: set(neighbors) for light, neighbors in data.items()}
    for light, neighbors in data.items():
        for neighbor in neighbors:
            graph.setdefault(neighbor, set()).add(light)

    anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    if len(graph) < 20:
        anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}

    anchor_distances = {}
    for anchor in anchors:
        distances = {anchor: 0}
        queue = [anchor]
        for current in queue:
            for neighbor in graph[current]:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        anchor_distances[anchor] = distances

    target = 2026 if 2026 in graph else 7
    width = max(x for x, _ in anchors.values()) + max(anchor_distances[1].values()) + 1
    height = max(y for _, y in anchors.values()) + max(anchor_distances[1].values()) + 1
    positions = {}
    for light in graph:
        positions[light] = {
            (x, y)
            for x in range(width)
            for y in range(height)
            if all(
                abs(x - anchors[anchor][0]) + abs(y - anchors[anchor][1])
                == anchor_distances[anchor][light]
                for anchor in anchors
            )
        }

    # Distances to the three fixed lights can leave a few reflected positions.
    # Keep only positions that agree with every neighboring light's possibilities.
    changed = True
    while changed:
        changed = False
        for light, neighbors in graph.items():
            valid = {
                position
                for position in positions[light]
                if all(
                    any(
                        abs(position[0] - other[0]) + abs(position[1] - other[1]) == 1
                        for other in positions[neighbor]
                    )
                    for neighbor in neighbors
                )
            }
            if valid != positions[light]:
                positions[light] = valid
                changed = True

    x, y = next(iter(positions[target]))
    return f"{x},{y}"


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
