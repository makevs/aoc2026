"""Starting point for an Advent of Code solution."""

from functools import cache
from heapq import heappop, heappush

from aoc import example_block

EXAMPLE = example_block(2026, 12, 2)

EXAMPLES: list[tuple[int, str, object]] = [
    (1, example_block(2026, 12, 2), 40),
    (1, example_block(2026, 12, 1), 19472200),
]


def parse(text: str):
    if not text.lstrip().startswith('Room '):
        return [row for row in text.splitlines() if row and set(row) <= {"#", "."}]
    rooms = {}
    rows = text.splitlines()
    for i, row in enumerate(rows):
        if not row.startswith('Room '):
            continue
        name = row.split('"')[1]
        diagrams = []
        j = i + 1
        while j < len(rows) and len(diagrams) < 2:
            if not rows[j]:
                j += 1
                continue
            width = len(rows[j])
            diagram = rows[j:j + width]
            diagrams.append(diagram)
            j += width
        rooms[name] = (diagrams[0], diagrams[1])
    return rooms


def part1(data):
    """Find the shortest left-to-right path through the expanded workshop."""
    if isinstance(data, list):
        height, width = len(data), len(data[0])
        todo = [(0, y, 0) for y in range(height) if data[y][0] == "."]
        best = {(y, 0): 0 for _, y, _ in todo}
        while todo:
            cost, y, x = heappop(todo)
            if x == width - 1:
                return cost
            if cost != best[(y, x)]:
                continue
            for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < height and 0 <= nx < width and data[ny][nx] == ".":
                    if cost + 1 < best.get((ny, nx), float("inf")):
                        best[(ny, nx)] = cost + 1
                        heappush(todo, (cost + 1, ny, nx))
        return float("inf")
    names = tuple(data)
    size = len(data[names[0]][0])
    middle = size // 2
    sides = ((0, -1), (0, 1), (-1, 0), (1, 0))

    def distances(layout, weights):
        # A node is a room cell and one of its four doorway ports.
        graph = {}
        opposite = (1, 0, 3, 2)
        for y in range(size):
            for x in range(size):
                kind = layout[y][x]
                if kind not in weights:
                    continue
                for side in range(4):
                    graph[(y, x, side)] = []
                inside = weights[kind]
                for a in range(4):
                    for b in range(4):
                        if inside[a][b] < inf:
                            graph[(y, x, a)].append(((y, x, b), inside[a][b]))
        for y in range(size):
            for x in range(size):
                for side, (dy, dx) in enumerate(sides):
                    ny, nx = y + dy, x + dx
                    if not (0 <= ny < size and 0 <= nx < size):
                        continue
                    other = opposite[side]
                    graph[(y, x, side)].append(((ny, nx, other), 1))

        result = [[inf] * 4 for _ in range(4)]
        for start_side in range(4):
            starts = []
            if start_side == 0:
                starts = [((y, 0, 0), 0) for y in range(size)]
            elif start_side == 1:
                starts = [((y, size - 1, 1), 0) for y in range(size)]
            elif start_side == 2:
                starts = [((0, x, 2), 0) for x in range(size)]
            else:
                starts = [((size - 1, x, 3), 0) for x in range(size)]
            todo = [(cost, node) for node, cost in starts]
            best = dict(starts)
            while todo:
                cost, node = heappop(todo)
                if cost != best[node]:
                    continue
                y, x, port = node
                for end_side, condition in enumerate(
                    (
                        x == 0,
                        x == size - 1,
                        y == 0,
                        y == size - 1,
                    )
                ):
                    if condition and port == end_side:
                        result[start_side][end_side] = min(result[start_side][end_side], cost)
                for nxt, edge in graph[node]:
                    new_cost = cost + edge
                    if new_cost < best.get(nxt, inf):
                        best[nxt] = new_cost
                        heappush(todo, (new_cost, nxt))
        return result

    from math import inf

    # Leaf rooms are their mundane floor maps; each deeper level substitutes
    # the recursive room-name grid and uses the previous level's port costs.
    def floor_costs(rows):
        # Shortest paths between the four fixed doorway cells in a mundane room.
        openings = ((middle, 0), (middle, size - 1), (0, middle), (size - 1, middle))
        out = [[inf] * 4 for _ in range(4)]
        for source, (sy, sx) in enumerate(openings):
            if rows[sy][sx] != ".":
                continue
            dist = {(sy, sx): 0}
            todo = [(0, sy, sx)]
            while todo:
                cost, y, x = heappop(todo)
                if cost != dist[(y, x)]:
                    continue
                for target, point in enumerate(openings):
                    if (y, x) == point:
                        out[source][target] = cost
                for dy, dx in sides:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < size and 0 <= nx < size and rows[ny][nx] == ".":
                        if cost + 1 < dist.get((ny, nx), inf):
                            dist[(ny, nx)] = cost + 1
                            heappush(todo, (cost + 1, ny, nx))
        return out

    @cache
    def room_costs(kind, depth):
        room_layout, mundane = data[kind]
        if depth == 0:
            return floor_costs(mundane)
        return distances(room_layout, {name: room_costs(name, depth - 1) for name in names})

    # The workshop starts with one recursive deployment of room T.
    root = "T"
    layout = data[root][0]
    # Build the top-level boundary-to-boundary graph after eight expansions.
    child_costs = {name: room_costs(name, 8) for name in names}
    result = distances(layout, child_costs)
    return result[0][1]


def part2(data):
    """Solve part two for parsed data and return its answer."""
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
