"""Starting point for an Advent of Code solution."""

EXAMPLE = """rybryb"""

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
    """Rearrange instructions to maximize each move greedily."""
    remaining = {color: data.count(color) for color in COLORS}
    position = 0
    distance = 0

    for _ in data:
        best_color = None
        best_step = -1
        for color in COLORS:
            if remaining[color] == 0:
                continue
            target = COLORS.index(color)
            step = (target - position) % len(COLORS)
            if step == 0:
                step = len(COLORS)
            if step > best_step:
                best_color = color
                best_step = step

        remaining[best_color] -= 1
        distance += best_step
        position = COLORS.index(best_color)

    return distance


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
