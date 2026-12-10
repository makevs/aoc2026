"""Find the minimum total robot travel for each region."""

from collections import deque
from functools import lru_cache

EXAMPLE = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

EXAMPLES: list[tuple[int, str, object]] = [
    (1, """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################""", 28),
    (1, """#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#...#.#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################""", 36),
    (1, """#########################
#@..#...#@....#.#@......#
#.#.#.#.#####.#.#.#######
#.#...#.#.....#.#.....#.#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""", 48),
    (1, EXAMPLE, 48384),
]


EXAMPLES = [
    (1, EXAMPLE.split("\n\n")[0], 28),
    (1, EXAMPLE.split("\n\n")[1], 36),
    (1, EXAMPLE.split("\n\n")[2], 48),
    (1, EXAMPLE, 48384),
]


def parse(text: str):
    return [region.splitlines() for region in text.strip().split("\n\n")]


def region_cost(rows: list[str]) -> int:
    walkable = {
        (x, y)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile in ".@S"
    }
    robots = [
        (x, y)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile == "@"
    ]
    shelters = [
        (x, y)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile == "S"
    ]

    distances = []
    for start in robots:
        found = {start: 0}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if neighbor in walkable and neighbor not in found:
                    found[neighbor] = found[(x, y)] + 1
                    queue.append(neighbor)
        distances.append([found.get(shelter, 10**9) for shelter in shelters])

    @lru_cache(maxsize=None)
    def assign(robot: int, used: int) -> int:
        if robot == len(robots):
            return 0
        return min(
            distances[robot][shelter] + assign(robot + 1, used | (1 << shelter))
            for shelter in range(len(shelters))
            if not used & (1 << shelter)
        )

    return assign(0, 0)


def part1(data):
    product = 1
    for rows in data:
        product *= region_cost(rows)
    return product


def part2(data):
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
