"""Search over integer domains and deterministic state machines."""


from typing import Any, Callable


def binary_search_first(lo: int, hi: int, predicate: Callable[[int], bool]) -> int:
    """Return the first value in ``[lo, hi)`` for which predicate is true."""
    while lo < hi:
        middle = (lo + hi) // 2
        if predicate(middle):
            hi = middle
        else:
            lo = middle + 1
    return lo


def find_cycle(state: Any, step: Callable[[Any], Any]) -> tuple[int, int]:
    """Return ``(mu, lambda)``: cycle start and cycle length."""
    seen = {}
    index = 0
    while state not in seen:
        seen[state] = index
        state = step(state)
        index += 1
    return seen[state], index - seen[state]


def nth_state(state: Any, step: Callable[[Any], Any], n: int) -> Any:
    """Return state ``n`` steps later, using cycle ``mu`` start and ``lambda`` length."""
    if n < 0:
        raise ValueError("n must be non-negative")
    mu, period = find_cycle(state, step)
    steps = n if n < mu else mu + (n - mu) % period
    for _ in range(steps):
        state = step(state)
    return state
