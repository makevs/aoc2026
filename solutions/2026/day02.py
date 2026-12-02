"""Starting point for an Advent of Code solution."""

EXAMPLE = """obbvb"""

COLORS = "roygbv"


def parse(text: str) -> str:
    """Return the waypoint instruction sequence."""
    return text.strip()


def part1(data: str) -> int:
    """Calculate the total distance traveled through the waypoints."""
    position = 0
    distance = 0

    for instruction in data:
        target = COLORS.index(instruction)
        step = (target - position) % len(COLORS)
        if step == 0:
            step = len(COLORS)
        distance += step
        position = target

    return distance


def part2(data):
    """Solve part two once its instructions are available."""
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
