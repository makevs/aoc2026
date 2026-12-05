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

EXAMPLE = """[9] [*9] [/2] [1->9] [oct] [bksp]"""

EXAMPLES: list[tuple[int, str, object]] = [
    (1, EXAMPLE, 4268),
    (2, EXAMPLE, 35332647),
]


def parse(text: str):
    """Parse puzzle text and return data consumed by both parts."""
    return text.split()


def part1(data):
    """Solve part one for parsed data and return its answer."""
    reachable = {0}
    frontier = {0}
    for _ in range(3):
        next_frontier = set()
        for value in frontier:
            for button in data:
                action = button[1:-1]
                if action == "bksp":
                    result = value // 10
                elif action == "oct":
                    result = int(oct(value)[2:])
                elif action.startswith("*"):
                    result = value * int(action[1:])
                elif action.startswith("/"):
                    result = value // int(action[1:])
                elif "->" in action:
                    source, target = action.split("->")
                    result = int(str(value).replace(source, target))
                else:
                    result = int(str(value) + action) if value else int(action)
                next_frontier.add(result)
        reachable.update(next_frontier)
        frontier = next_frontier
    return sum(reachable)


def part2(data):
    """Solve part two for parsed data and return its answer."""
    reachable = {0}
    frontier = [0]
    while frontier:
        value = frontier.pop()
        for button in data:
            action = button[1:-1]
            if action == "bksp":
                result = value // 10
            elif action == "oct":
                result = int(oct(value)[2:])
            elif action.startswith("*"):
                result = value * int(action[1:])
            elif action.startswith("/"):
                result = value // int(action[1:])
            elif "->" in action:
                source, target = action.split("->")
                result = int(str(value).replace(source, target))
            else:
                result = int(str(value) + action) if value else int(action)

            if result <= 9999 and result not in reachable:
                reachable.add(result)
                frontier.append(result)
    return sum(reachable)


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
