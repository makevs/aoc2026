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
    example_block,
)

EXAMPLE = example_block(2026, 11, 1)

EXAMPLES: list[tuple[int, str, object]] = [
    (1, example_block(2026, 11, 1), 3545),
    (2, example_block(2026, 11, 1), 40),
]


def parse(text: str):
    """Parse instructions as operation, value, and optional condition."""
    import re

    program = []
    for line in text.splitlines():
        match = re.fullmatch(
            r"acc = (?:acc \+ ([-+]?[0-9]+)|([-+]?[0-9]+) - acc)(?: if acc ([<>]) ([-+]?[0-9]+))?",
            line,
        )
        if match is None:
            raise ValueError(f"invalid instruction: {line}")
        addition, subtraction, operator, threshold = match.groups()
        if addition is not None:
            value = int(addition)
            reverse = False
        else:
            value = int(subtraction)
            reverse = True
        condition = None if operator is None else (operator, int(threshold))
        program.append((reverse, value, condition))
    return program


def part1(data):
    """Solve part one for parsed data and return its answer."""
    acc = 2026
    for reverse, value, condition in data:
        if condition is not None:
            operator, threshold = condition
            if operator == "<" and not acc < threshold:
                continue
            if operator == ">" and not acc > threshold:
                continue
        acc = value - acc if reverse else acc + value
    return acc


def part2(data):
    """Solve part two for parsed data and return its answer."""
    intervals = [(2026, 2026)]

    def intersect(interval, bounds):
        lo, hi = interval
        bound_lo, bound_hi = bounds
        if bound_lo is not None and (lo is None or lo < bound_lo):
            lo = bound_lo
        if bound_hi is not None and (hi is None or hi > bound_hi):
            hi = bound_hi
        return None if lo is not None and hi is not None and lo > hi else (lo, hi)

    def merge(ranges):
        ranges.sort(key=lambda interval: float("-inf") if interval[0] is None else interval[0])
        merged = []
        for lo, hi in ranges:
            if not merged:
                merged.append([lo, hi])
                continue
            previous = merged[-1]
            if previous[1] is None or lo is None or lo <= previous[1] + 1:
                if previous[1] is None or hi is None:
                    previous[1] = None
                else:
                    previous[1] = max(previous[1], hi)
            else:
                merged.append([lo, hi])
        return [(lo, hi) for lo, hi in merged]

    for reverse, value, condition in reversed(data):
        preimages = []
        for lo, hi in intervals:
            if reverse:
                mapped = (None if hi is None else value - hi,
                          None if lo is None else value - lo)
            else:
                mapped = (None if lo is None else lo - value,
                          None if hi is None else hi - value)

            if condition is None:
                preimages.append(mapped)
                continue

            operator, threshold = condition
            if operator == "<":
                active = (None, threshold - 1)
                inactive = (threshold, None)
            else:
                active = (threshold + 1, None)
                inactive = (None, threshold)

            skipped = intersect((lo, hi), inactive)
            if skipped is not None:
                preimages.append(skipped)
            executed = intersect(mapped, active)
            if executed is not None:
                preimages.append(executed)

        intervals = merge(preimages)

    return sum(hi - lo + 1 for lo, hi in intervals)


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
