# Advent of Code toolkit

Standard-library-only Python helpers plus a small CLI for AoC.

## Setup

```sh
uv sync
```

Put your session cookie in `AOC_SESSION`, `.aoc_session` (copy `.aoc_session.example`; gitignored)
or `~/.config/aocd/token`. `AOC_USER_AGENT` is required and must contain a contact email (AoC asks automated
tools to identify themselves); keep it in your shell profile, not the repo. `AOC_YEAR` defaults to 2026.

## Daily workflow

```sh
uv run aoc solve 1 --wait        # fetch, solve, submit, and continue to part 2
uv run aoc solve                 # today's day in December
uv run aoc solve 2 --no-submit   # solve and print the answer without submitting
uv run aoc submit 1 1 ANSWER     # submit an answer manually
```

Each solution defines `parse(text)`, `part1(data)`, `part2(data)`. A part that
still raises `NotImplementedError` is reported as "not implemented". Solution
files declare examples as `(part, input_text, expected_answer)` entries in
`EXAMPLES`; verify examples and print the cached real-input result with
`uv run aoc check N --part P`. Files also have an inline `EXAMPLE` string runnable with
`uv run python solutions/2026/day01.py`. `aoc solve` pre-fetches the puzzle and
input, then submits answers returned by the solution functions and continues
when part 2 unlocks. Use `--no-submit` to print an answer for manual review;
`aoc submit` remains available for manual submissions. The session cookie can
be stored in `AOC_SESSION`, `.aoc_session`, or `~/.config/aocd/token`.
Codex must not run `aoc solve`, `aoc submit`, or `aoc fetch`.
Each accepted answer commits the day's solution file (`Solve 2026 day N part P`),
so `git show` on the part 2 commit is exactly what part 2 changed. Puzzle text,
inputs, examples and Codex logs are gitignored.

## Modules (everything re-exported from `aoc`)

| Module | Contents |
|---|---|
| `aoc.parse` | `ints` (signed; `"3-4"` → `[3, -4]`), `uints`, `floats`, `lines`, `paragraphs`, `words`, `grid`, `chunks` |
| `aoc.inputs` | `example_block(year, day, n)` extracts the 1-based nth fenced block from a cached puzzle |
| `aoc.grid` | `(row, col)` points, `UP/DOWN/LEFT/RIGHT`, `DIRS4` (clockwise), `DIRS8`, `turn_left/right`, `manhattan`, `Grid` (get/set, bounds, neighbors, find, rotate, transpose, copy), `sparse_grid` |
| `aoc.graph` | `bfs`, `bfs_path`, `dijkstra`, `astar`, `flood_fill`, `connected_components`, `topological_sort`, `UnionFind`, `floyd_warshall`, `longest_path_dag`. Neighbor functions are callables, so any hashable state works |
| `aoc.maths` | `lcm`, `extended_gcd`, `mod_inverse`, `crt` (non-coprime too), `shoelace_area`/`shoelace_area2`, `picks_interior(area2, boundary)`, `solve_linear_2x2` (exact `Fraction`s), `divisors`, `is_prime`, `primes_upto`, `prod`, `sign` |
| `aoc.ranges` | half-open `[start, end)` intervals: `merge_intervals`, `interval_intersection`, `subtract_interval`, `total_covered` |
| `aoc.search` | `binary_search_first`, `find_cycle` → `(mu, lambda)`, `nth_state` (jump ahead N steps via cycle detection) |
| `aoc.util` | `timer`, `memoize`, `sliding_window`, `pairwise`, `flatten`, `counter_most_common`, `print_grid` |

```sh
uv run pytest
```
