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

EXAMPLES: list[tuple[int, str, object]] = [(1, EXAMPLE, 6)]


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
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
