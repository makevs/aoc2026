"""Count grid-aligned squares whose corners are trees."""

EXAMPLE = """#...#
.....
.....
.....
#...#"""


def parse(text: str):
    return [line for line in text.splitlines() if line]


def part1(data):
    trees = {(x, y) for y, row in enumerate(data) for x, cell in enumerate(row) if cell == "#"}
    count = 0
    for x1, y1 in trees:
        for x2, y2 in trees:
            if x2 > x1 and y2 > y1 and x2 - x1 == y2 - y1:
                if (x1, y2) in trees and (x2, y1) in trees:
                    count += 1
    return count


def part2(data):
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
