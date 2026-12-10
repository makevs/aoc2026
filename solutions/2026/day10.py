"""Find the minimum total robot travel for each region."""

from collections import deque
from functools import lru_cache
from heapq import heappop, heappush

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
    (2, """###################
#*@*#...#*@*....#*@*....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....*S*#...#*S*#...#*S*#
###################""", 21),
    (2, """#########################
#*@*..#.#*@*....#*@*..#.#*@*....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....*S*#....*S*#....*S*#....*S*#
#########################""", 16),
    (2, """#########################
#*@*..#...#*@*....#.#*@*......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....*S*#.....#*S*#...#..*S*#
#########################""", 34),
]


def parse(text: str):
    return [
        [row.replace("*", "") for row in region.splitlines()]
        for region in text.strip().split("\n\n")
    ]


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
    product = 1
    for rows in data:
        product *= broadcast_cost(rows)
    return product


def broadcast_cost(rows: list[str]) -> int:
    walkable = {
        (x, y)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile in ".@S"
    }
    start = tuple(sorted(
        (x, y)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile == "@"
    ))
    shelters = {
        (x, y)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile == "S"
    }
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
    distance_maps = []
    for shelter in shelters:
        distances = {shelter: 0}
        pending = deque([shelter])
        while pending:
            x, y = pending.popleft()
            for dx, dy in directions:
                neighbor = (x + dx, y + dy)
                if neighbor in walkable and neighbor not in distances:
                    distances[neighbor] = distances[(x, y)] + 1
                    pending.append(neighbor)
        distance_maps.append(distances)

    @lru_cache(maxsize=None)
    def heuristic(positions: tuple[tuple[int, int], ...]) -> int:
        return max(
            min(distance_maps[index].get(position, 10**9) for index in range(len(shelters)))
            for position in positions
        )

    queue = []
    heappush(queue, (heuristic(start), 0, start))
    best = {start: 0}

    while queue:
        _, distance, positions = heappop(queue)
        if distance != best[positions]:
            continue
        if all(position in shelters for position in positions):
            return distance

        occupied = set(positions)
        for dx, dy in directions:
            moved = [
                (x + dx, y + dy) in walkable
                for x, y in positions
            ]
            next_positions = [
                (x + dx, y + dy) if moved[index] else (x, y)
                for index, (x, y) in enumerate(positions)
            ]
            while True:
                blocked = [
                    index
                    for index, target in enumerate(next_positions)
                    if moved[index]
                    and target in occupied
                    and target == positions[positions.index(target)]
                    and next_positions[positions.index(target)] == target
                ]
                if not blocked:
                    break
                for index in blocked:
                    moved[index] = False
                    next_positions[index] = positions[index]
            state = tuple(sorted(next_positions))
            next_distance = distance + 1
            if next_distance < best.get(state, 10**9):
                best[state] = next_distance
                heappush(queue, (next_distance + heuristic(state), next_distance, state))
    return 0


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
