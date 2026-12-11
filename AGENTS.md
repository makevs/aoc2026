# Solving Advent of Code puzzles fast

Goal: correct answers for both parts in as few iterations as possible. Runtime under ~1 s is nice; correctness first.

## Inputs you get

- `aoc solve` pre-fetches puzzle text at `puzzles/<year>/dayNN.md` and input at `inputs/<year>/dayNN.txt` before invoking Codex. Part 2 appears only after part 1 is solved, so a run may cover part 1 only.
- Answers are submitted automatically by the CLI from `part1`/`part2` return values. Those functions must return exactly the answer (an `int` or `str`, not a tuple) and must not print debug alternatives. Codex never runs `aoc solve`, `aoc submit`, or `aoc fetch`. Never print, copy or commit the session token (`.aoc_session`, `~/.config/aocd/token`).

## Workflow

1. The human runs `uv run aoc solve N --wait`, which creates the solution if needed, pre-fetches puzzle/input, solves, and submits answers automatically. Use `--no-submit` for answer review without submission.
2. Use `example_block(year, day, n)` for fenced puzzle examples instead of copying them by hand; declare each stated answer in `EXAMPLES` as `(part, input_text, expected_answer)`.
3. Write `parse`, then `part1`. Run `uv run aoc check N --part 1` until all declared examples match.
4. Run `uv run aoc run N --part 1` on the real input.
5. Same for part 2 when its text is available. Keep part 1 working; extend `parse` rather than forking it.
6. Report: both answers, example results vs. expected, runtime from the CLI output.

## Speed rules

- **Reuse the toolkit first.** Everything is re-exported from `aoc` (see the README table): `ints`, `lines`, `paragraphs`, `grid`/`Grid`, `DIRS4`/`DIRS8`, `bfs`, `dijkstra`, `astar`, `flood_fill`, `UnionFind`, `topological_sort`, `crt`, `lcm`, `shoelace_area`/`picks_interior`, `merge_intervals`, `find_cycle`/`nth_state`, `binary_search_first`, `memoize`. Don't rewrite these. Read `aoc/<module>.py` for exact signatures.
- **Parse with `ints()`** whenever a line is just numbers mixed with text; it handles negatives. Check whether the puzzle has negative numbers or `-` used as a separator (`"3-4"` parses as `[3, -4]`; use `uints` then).
- **Read the input before designing.** Check its size and shape (`wc -l`, `head`). Sizes tell you whether brute force is fine (part 1 usually) or part 2 needs something smarter.
- **The real input always has an answer.** If your code can't produce one (unresolved, missing data, no solution), your model of the puzzle is wrong, not the input. Never report the input as broken or incomplete; rethink the approach.
- **Example passes, real input fails?** Look for: off-by-one in inclusive/exclusive ranges, trailing newline / empty lines, grids with ragged rows, numbers larger in the real input, assumptions only the example satisfies.
- **Part 2 patterns to recognise:**
  - "after 1000000000 steps / cycles" → `find_cycle` / `nth_state`.
  - Huge counts or ranges → interval arithmetic (`aoc.ranges`), not sets of points.
  - Several independent loops that must align → `lcm` / `crt`. Verify the input really has that cycle structure first.
  - Polygon area from a path → `shoelace_area2` + `picks_interior`.
  - Counting paths / arrangements → recursion with `functools.cache` on a hashable state.
  - Shortest path with extra state (direction, steps, keys) → put the state in the node tuple and use `dijkstra`/`bfs`.
  - Positions/values defined by relations to each other (offsets, midpoints, sums) → treat them as equations and solve them (substitution, or Gaussian elimination with `fractions.Fraction`), not only forward propagation: some unknowns are determined only backwards or jointly.
  - Brute force too slow → inspect the input for structure (the real inputs are usually crafted to allow a shortcut); explain the assumption in a comment.
- **Python speed:** sets/dicts of tuples or complex numbers for sparse grids, `collections.deque` for BFS, `heapq` for Dijkstra, avoid copying big structures inside loops. Don't add dependencies; the toolkit is stdlib-only.
- **Don't over-engineer.** One file per day, no new modules or abstractions. If you find a helper that would clearly be reused across days, mention it in the report instead of adding it.

## Verification

- Example answers must match the puzzle text before you trust the real answer.
- `uv run pytest` must still pass if you touched anything under `aoc/`.
- Run `uv run python solutions/<year>/dayNN.py` once to confirm the inline `EXAMPLE` works.

## Report format

```
Day N
Part 1: <answer>   (example: <got> / expected <expected>, <runtime>s)
Part 2: <answer or "not available">
Approach: <one or two lines>
Assumptions about the input: <any, or "none">
COMMIT: Solve day N part 1[/2]
```
