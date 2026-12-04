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

EXAMPLE_PART1 = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

EXAMPLE = "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"


def parse(text: str):
    """Parse puzzle text and return data consumed by both parts."""
    return [line for line in text.splitlines() if line]


def part1(data):
    """Return the total shortest instruction sequence length."""
    total = 0
    for barcode in data:
        for period in range(1, len(barcode) + 1):
            instructions = [None] * period
            for index, color in enumerate(barcode):
                if color == "?":
                    continue
                slot = index % period
                if instructions[slot] is not None and instructions[slot] != color:
                    break
                instructions[slot] = color
            else:
                total += period
                break
    return total


def part2(data):
    """Return the shortest repeating instruction sequence for one barcode."""
    barcode = "".join(data)
    for period in range(1, len(barcode) + 1):
        instructions = [None] * period
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            slot = index % period
            if instructions[slot] is not None and instructions[slot] != color:
                break
            instructions[slot] = color
        else:
            return period
    return len(barcode)


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
