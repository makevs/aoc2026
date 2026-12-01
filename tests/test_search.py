from aoc.search import binary_search_first, find_cycle, nth_state


def brute_force(state, step, n):
    for _ in range(n):
        state = step(state)
    return state


def test_binary_search_first_finds_boundary():
    assert binary_search_first(0, 10, lambda x: x >= 4) == 4


def test_binary_search_first_returns_hi_when_never_true():
    assert binary_search_first(0, 10, lambda x: False) == 10


def test_find_cycle_with_tail():
    # 0 -> 1 -> 2 -> 3 -> 4 -> 2 ...  tail of 2, cycle length 3
    step = lambda x: x + 1 if x < 4 else 2
    assert find_cycle(0, step) == (2, 3)


def test_nth_state_matches_brute_force_around_cycle_start():
    step = lambda x: x + 1 if x < 4 else 2
    for n in range(0, 30):
        assert nth_state(0, step, n) == brute_force(0, step, n)


def test_nth_state_huge_n():
    step = lambda x: (x * 7 + 3) % 101
    n = 10**12
    mu, lam = find_cycle(0, step)
    reduced = mu + (n - mu) % lam
    assert nth_state(0, step, n) == brute_force(0, step, reduced)
