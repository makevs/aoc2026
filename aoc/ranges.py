"""Half-open interval helpers; intervals are ``[start, end)``."""


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or touching half-open intervals."""
    result = []
    for start, end in sorted(intervals):
        if result and start <= result[-1][1]:
            result[-1] = (result[-1][0], max(result[-1][1], end))
        else:
            result.append((start, end))
    return result


def interval_intersection(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int] | None:
    """Return the non-empty half-open intersection, or ``None``."""
    start, end = max(a[0], b[0]), min(a[1], b[1])
    return (start, end) if start < end else None


def subtract_interval(a: tuple[int, int], b: tuple[int, int]) -> list[tuple[int, int]]:
    """Return the pieces of half-open interval ``a`` left after removing ``b``."""
    intersection = interval_intersection(a, b)
    if intersection is None:
        return [a]
    result = []
    if a[0] < intersection[0]:
        result.append((a[0], intersection[0]))
    if intersection[1] < a[1]:
        result.append((intersection[1], a[1]))
    return result


def total_covered(intervals: list[tuple[int, int]]) -> int:
    """Return the total length covered by half-open intervals."""
    return sum(end - start for start, end in merge_intervals(intervals))
