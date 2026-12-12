"""Command-line interface for creating and running solutions."""

import argparse
from contextlib import redirect_stdout
import io
import json
import importlib.util
import os
from pathlib import Path
import re
import shutil
import signal
import sys
import subprocess
import time
from datetime import datetime, timedelta, timezone

from . import inputs


def _year(value: int | None) -> int:
    """Return an explicit year or the ``AOC_YEAR`` environment year."""
    return value or int(os.getenv("AOC_YEAR", "2026"))


def _solution(root: Path, year: int, day: int) -> Path:
    """Return the solution path for a year and day."""
    return Path(root) / "solutions" / str(year) / f"day{day:02d}.py"


def _final_day(year: int) -> int:
    """Return the final Advent of Code day for an event year."""
    return 12 if year >= 2025 else 25


def new(root: Path, day: int, year: int) -> None:
    """Create a solution and empty example, raising on an existing solution."""
    path = _solution(root, year, day)
    if path.exists():
        raise FileExistsError(f"solution already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(Path(root) / "solutions/template.py", path)
    example = Path(root) / "examples" / str(year) / f"day{day:02d}.txt"
    example.parent.mkdir(parents=True, exist_ok=True)
    example.touch(exist_ok=True)
    print(path)


def run(root: Path, day: int, year: int, part: int | None = None, example=None) -> None:
    """Run one or both solution parts using an optional example path."""
    path = _solution(root, year, day)
    if not path.exists():
        raise FileNotFoundError(f"solution not found: {path}")
    text = Path(example).read_text() if example else inputs.fetch_input(year, day, root)
    parts = [part] if part else [1, 2]
    for number in parts:
        start = time.perf_counter()
        answer = compute_answer(root, year, day, number, text)
        elapsed = time.perf_counter() - start
        if answer is None:
            print(f"part {number}: not implemented")
            continue
        print(f"part {number}: {answer} ({elapsed:.6f}s)")


def compute_answer(root: Path, year: int, day: int, part: int, text: str) -> str | None:
    """Load a solution and return one normalized answer, or None if unavailable."""
    path = _solution(root, year, day)
    spec = importlib.util.spec_from_file_location(f"solution_{year}_{day}", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_text(), path, "exec"), module.__dict__)
    try:
        data = module.parse(text)
        answer = getattr(module, f"part{part}")(data)
    except NotImplementedError:
        return None
    answer = str(answer).strip() if answer is not None else ""
    return answer or None


class ComputationTimeout(Exception):
    """Raised when one check computation exceeds its time limit."""


def _time_limit(seconds: float):
    """Temporarily apply a wall-clock limit to the current computation."""
    class Timer:
        def __enter__(self):
            self.handler = signal.getsignal(signal.SIGALRM)
            self.timer = signal.getitimer(signal.ITIMER_REAL)
            self.started = time.monotonic()
            signal.signal(signal.SIGALRM, self._timeout)
            signal.setitimer(signal.ITIMER_REAL, seconds)

        @staticmethod
        def _timeout(signum, frame):
            raise ComputationTimeout

        def __exit__(self, exc_type, exc_value, traceback):
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, self.handler)
            remaining, interval = self.timer
            if remaining:
                remaining = max(0, remaining - (time.monotonic() - self.started))
                signal.setitimer(signal.ITIMER_REAL, remaining, interval)

    return Timer()


def check(root: Path, day: int, year: int, part: int | None = None, timeout: float = 10) -> bool:
    """Check declared examples and report the cached real-input answer."""
    passed, _ = _check(root, day, year, part, timeout)
    return passed


def _check(root: Path, day: int, year: int, part: int | None = None, timeout: float = 10) -> tuple[bool, dict[int, str | None]]:
    """Check examples and return each part's computed real-input answer."""
    path = _solution(root, year, day)
    if not path.exists():
        raise FileNotFoundError(f"solution not found: {path}")
    spec = importlib.util.spec_from_file_location(f"solution_{year}_{day}", path)
    module = importlib.util.module_from_spec(spec)
    try:
        exec(compile(path.read_text(), path, "exec"), module.__dict__)
    except Exception as error:
        print(f"solution failed to load: {type(error).__name__}: {error}")
        return False, {}
    examples = getattr(module, "EXAMPLES", [])
    parts = [part] if part else [1, 2]
    success = True
    answers = {}
    for number in parts:
        selected = [(text, expected) for example_part, text, expected in examples if example_part == number]
        if not selected:
            print(f"no EXAMPLES for part {number}", flush=True)
            success = False
        for index, (text, expected) in enumerate(selected, 1):
            try:
                with _time_limit(timeout):
                    got = str(getattr(module, f"part{number}")(module.parse(text))).strip()
                expected_text = str(expected).strip()
                ok = got == expected_text
                print(f"example {index} (part {number}): got {got} / expected {expected_text}  {'OK' if ok else 'FAIL'}", flush=True)
            except ComputationTimeout:
                ok = False
                print(f"example {index} (part {number}): FAIL (timeout after {timeout:g}s — likely an infinite loop or a too-slow approach)", flush=True)
            except Exception as error:
                ok = False
                print(f"example {index} (part {number}): FAIL ({type(error).__name__}: {error})", flush=True)
            success = success and ok
        input_path = inputs.input_path(year, day, root)
        if not input_path.exists():
            raise FileNotFoundError(f"cached input not found: {input_path}")
        text = input_path.read_text().rstrip("\n")
        start = time.perf_counter()
        try:
            with _time_limit(timeout):
                answer = compute_answer(root, year, day, number, text)
        except ComputationTimeout:
            print(f"real input (part {number}): FAIL (timeout after {timeout:g}s — likely an infinite loop or a too-slow approach)", flush=True)
            success = False
            answers[number] = None
            continue
        except Exception as error:
            print(f"real input (part {number}): FAIL ({type(error).__name__}: {error})", flush=True)
            success = False
            answers[number] = None
            continue
        answers[number] = answer
        elapsed = time.perf_counter() - start
        print(f"real input (part {number}): {answer} ({elapsed:.6f}s)", flush=True)
    return success, answers


def default_day(now=None) -> int:
    """Return the AoC day today, requiring December."""
    current = now or datetime.now(timezone(timedelta(hours=-5)))
    if current.month != 12:
        raise ValueError("day is required outside December")
    return current.day


def solve(root: Path, day: int, year: int, wait: bool = False, no_submit: bool = False, attempts: int = 3) -> None:
    """Fetch today's materials and run Codex against the relevant part."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    inputs.user_agent()  # fail now, not after waiting for the unlock
    inputs.session_token(root)
    try:
        text = inputs.fetch_input(year, day, root)
        puzzle = inputs.fetch_puzzle(year, day, root)
    except RuntimeError as error:
        if not wait or "not unlocked yet" not in str(error):
            raise
        unlock = datetime(year, 12, day, tzinfo=timezone(timedelta(hours=-5)))
        local_unlock = unlock.astimezone()
        print(f"waiting until {local_unlock.strftime('%H:%M:%S')} local", flush=True)
        delay = (unlock.astimezone(timezone.utc) - datetime.now(timezone.utc)).total_seconds() + 0.3
        if delay > 0:
            time.sleep(delay)
        retry_deadline = time.monotonic() + 30
        while True:
            try:
                text = inputs.fetch_input(year, day, root)
                puzzle = inputs.fetch_puzzle(year, day, root)
                break
            except RuntimeError as retry_error:
                if "not unlocked yet" not in str(retry_error):
                    raise
                remaining = retry_deadline - time.monotonic()
                if remaining <= 0:
                    raise
                time.sleep(min(0.5, remaining))
    solution = _solution(root, year, day)
    if not solution.exists():
        new(root, day, year)
    log_path = root / ".codex-runs" / f"{year}-day{day:02d}-submissions.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    input_lines = text.splitlines()
    input_preview = "\n".join(line[:200] for line in input_lines[:10])
    input_path = f"inputs/{year}/day{day:02d}.txt"
    records = json.loads(log_path.read_text()) if log_path.exists() else []
    part = 2 if "Part Two" in puzzle else 1
    while True:
        if any(record["part"] == part and record["kind"] in ("correct", "already_solved") for record in records):
            if part == 1 and "Part Two" in puzzle:
                puzzle = inputs.fetch_puzzle(year, day, root)
                part = 2
                continue
            print("done")
            return
        if part == 2 and day == _final_day(year):
            if no_submit:
                print("part 2: free final star (answer 0)")
                return
            print("part 2: submitting 0")
            response = inputs.submit_answer(year, day, 2, "0", root)
            print(response)
            kind, detail = verdict(response)
            records.append({"part": 2, "answer": "0", "kind": kind, "detail": detail})
            log_path.write_text(json.dumps(records, indent=2) + "\n")
            if kind in ("correct", "already_solved"):
                print("done")
                return
            if "right level" in response.lower() or "stars" in response.lower():
                print("part 2: not enough stars to claim the free final star", file=sys.stderr)
            raise SystemExit(1)
        if not shutil.which("codex"):
            raise RuntimeError("codex is not on PATH")
        rejected = [record["answer"] for record in records if record["part"] == part and record["kind"] == "wrong"]
        check_failure = ""
        repeated_answer_failure = ""
        for attempt in range(1, attempts + 1):
            output = root / ".codex-runs" / f"{year}-day{day:02d}-part{part}.md"
            input_block = (
                f"Full input ({input_path}):\n{text}\n\n"
                if len(text) <= 30000
                else (
                    f"Input shape: {len(input_lines)} lines, max line length "
                    f"{max(map(len, input_lines), default=0)} characters. First 10 lines "
                    "(each truncated to 200 characters; lines are truncated). The full file is at "
                    f"{input_path}:\n{input_preview}\n\n"
                )
            )
            prompt = (
                f"Solve Advent of Code {year} day {day} part {part} following AGENTS.md.\n\n"
                "AGENTS.md is already in your context and this prompt contains everything needed; "
                "do not read other files or explore the repo. Write the solution, put every example from the "
                "puzzle text with a stated answer for this part into EXAMPLES in the solution file (exact input "
                "and expected answer). For examples shown in a fenced block, import and use "
                "`example_block(YEAR, DAY, N)` with the actual year, day, and block number; never retype it. "
                "A block with several sub-examples separated by blank lines may be sliced, e.g. "
                "`example_block(...).split(\"\\n\\n\")[0]`. Only type out short inline examples from prose. "
                "EXAMPLE can use `example_block` too. Verify by running exactly "
                f"`uv run aoc check {day} --year {year} --part {part}` and rerun it after each fix. Do not write "
                "any other check or verification script or alternate solver. Edit files with apply_patch only. "
                "Never write "
                "to /tmp; scratch files go in .codex-runs/. Do not fetch anything or "
                "submit answers. After verification, your final message must be just one line: "
                f"Part {part}: <answer> (examples ok) — no report or change list.\n\n"
                f"Puzzle text (puzzles/{year}/day{day:02d}.md):\n{inputs._label_fenced_blocks(puzzle)}\n\n"
                f"{input_block}"
                f"Current solution (solutions/{year}/day{day:02d}.py):\n{solution.read_text()}"
            )
            if rejected:
                previous = next(
                    record for record in reversed(records)
                    if record["part"] == part and record["kind"] == "wrong"
                )
                prompt += (
                    f" Your previous answer {rejected[-1]} was rejected by Advent of Code "
                    f"({previous['detail'] or 'wrong'}). All rejected answers for this part: "
                    f"{', '.join(rejected)}. Find the bug; re-check the example and the puzzle text."
                )
            if check_failure:
                prompt += f"\n\nThe CLI's `aoc check` failed after your last run:\n{check_failure}Fix it."
            if repeated_answer_failure:
                prompt += f"\n\n{repeated_answer_failure}"
            command = ["codex", "exec"]
            if attempt > 1 or rejected or check_failure:
                command.extend(["-c", 'model_reasoning_effort="high"'])
            command.extend(["-s", "workspace-write", "-C", str(root), "-o", str(output), prompt])
            print(f"part {part}: running Codex")
            try:
                env = os.environ.copy()
                env["UV_CACHE_DIR"] = str(root / ".codex-runs" / "uv-cache")
                env["UV_OFFLINE"] = "1"
                env["PYTHONDONTWRITEBYTECODE"] = "1"
                output.unlink(missing_ok=True)
                subprocess.run(command, stdin=subprocess.DEVNULL, check=True, env=env)
            except subprocess.CalledProcessError:
                raise SystemExit(1)
            check_output = io.StringIO()
            with redirect_stdout(check_output):
                check_passed, checked_answers = _check(root, day, year, part)
            if not check_passed:
                failure = check_output.getvalue()
                print(failure, end="")
                if attempt < attempts:
                    check_failure = failure
                    conclusion = output.read_text().strip() if output.exists() else ""
                    if conclusion:
                        check_failure += (
                            f"Your last run ended with {conclusion!r}, but the check above failed. If you "
                            "concluded the input is broken or has no answer, that is wrong: the real input "
                            "always has one. First compare any hand-typed example input with the puzzle text "
                            "(use example_block instead of retyping); if the inputs match, re-read the puzzle "
                            "and question the core assumption.\n"
                        )
                    continue
                raise SystemExit(1)
            answer = checked_answers.get(part)
            if answer is None:
                print(f"part {part}: no answer", file=sys.stderr)
                raise SystemExit(1)
            if no_submit:
                print(answer)
                return
            prior_wrong = any(record["part"] == part and record["answer"] == answer and record["kind"] == "wrong" for record in records)
            if prior_wrong:
                kind, detail = "wrong", next(record["detail"] for record in records if record["part"] == part and record["answer"] == answer and record["kind"] == "wrong")
                repeated_answer_failure = (
                    f"Your new attempt produced {answer} again, which was already rejected. "
                    "Your approach is wrong, not a detail: re-read the puzzle text and question your core assumption."
                )
            else:
                print(f"part {part}: submitting {answer}")
                while True:
                    response = inputs.submit_answer(year, day, part, answer, root)
                    kind, detail = verdict(response)
                    if kind != "rate_limited":
                        break
                    records.append({"part": part, "answer": answer, "kind": kind, "detail": detail})
                    log_path.write_text(json.dumps(records, indent=2) + "\n")
                    minutes, seconds = divmod(detail, 60)
                    wait_text = f"{minutes}m {seconds}s" if minutes else f"{seconds}s"
                    print(f"part {part}: rate-limited ({wait_text}), waiting")
                    time.sleep(detail + 1)
            records.append({"part": part, "answer": answer, "kind": kind, "detail": detail})
            log_path.write_text(json.dumps(records, indent=2) + "\n")
            if kind == "correct":
                commit_solution(root, year, day, part)
            if kind in ("correct", "already_solved"):
                if part == 1:
                    puzzle = inputs.fetch_puzzle(year, day, root)
                    if "Part Two" in puzzle:
                        part = 2
                        break
                print("done")
                return
            rejected.append(answer)
            if attempt < attempts:
                print(f"part {part}: wrong ({detail or 'wrong'}), retrying {attempt + 1}/{attempts}")
            else:
                raise SystemExit(1)


def commit_solution(root: Path, year: int, day: int, part: int) -> None:
    """Commit the day's solution file so each accepted part gets its own diff."""
    path = _solution(root, year, day).relative_to(root)
    git = ["git", "-C", str(root)]
    added = subprocess.run([*git, "add", "--", str(path)], capture_output=True, text=True)
    staged = subprocess.run([*git, "diff", "--cached", "--quiet", "--", str(path)])
    if added.returncode != 0 or staged.returncode == 0:
        return
    message = f"Solve {year} day {day} part {part}"
    result = subprocess.run([*git, "commit", "-q", "-m", message, "--", str(path)], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"part {part}: committed ({message})")
    else:
        print(f"part {part}: commit failed: {result.stderr.strip()}", file=sys.stderr)


def verdict(response: str) -> tuple[str, str | int | None]:
    """Classify an Advent of Code answer response."""
    lowered = response.lower()
    if "that's the right answer" in lowered:
        return "correct", None
    if "too recently" in lowered or ("you have" in lowered and "left to wait" in lowered):
        minutes = re.search(r"(\d+)m", lowered)
        seconds = re.search(r"(\d+)s", lowered)
        return "rate_limited", (int(minutes.group(1)) * 60 if minutes else 0) + (int(seconds.group(1)) if seconds else 0)
    if "already complete" in lowered or "already solved" in lowered:
        return "already_solved", None
    if "too high" in lowered:
        return "wrong", "too high"
    if "too low" in lowered:
        return "wrong", "too low"
    return "wrong", "wrong"


def submit(root: Path, day: int, part: int, answer: str, year: int) -> bool:
    """Submit an answer, print the parsed verdict, and report next workflow."""
    response = inputs.submit_answer(year, day, part, answer, root)
    kind, detail = verdict(response)
    if kind == "correct":
        print("correct")
        if part == 1:
            print(f"next: uv run aoc solve {day}")
        return True
    if kind == "rate_limited":
        minutes, seconds = divmod(detail, 60)
        wait_text = f"{minutes}m {seconds}s" if minutes else f"{seconds}s"
        print(f"rate-limited: {wait_text} left")
    elif kind == "already_solved":
        print("already solved")
    elif detail == "too high":
        print("wrong (too high)")
    elif detail == "too low":
        print("wrong (too low)")
    else:
        print("wrong")
    return False


def main(argv: list[str] | None = None) -> None:
    """Parse CLI arguments and run a command; user errors exit with status one."""
    parser = argparse.ArgumentParser(prog="aoc")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("new", "run", "fetch", "solve", "submit", "check"):
        subparser = subparsers.add_parser(command)
        if command == "solve":
            subparser.add_argument("day", type=int, nargs="?")
            subparser.add_argument("--wait", action="store_true")
            subparser.add_argument("--no-submit", action="store_true")
            subparser.add_argument("--attempts", type=int, default=3)
        elif command == "submit":
            subparser.add_argument("day", type=int)
            subparser.add_argument("part", type=int, choices=(1, 2))
            subparser.add_argument("answer")
        else:
            subparser.add_argument("day", type=int)
        subparser.add_argument("--year", type=int)
        if command in ("run", "check"):
            subparser.add_argument("--part", type=int, choices=(1, 2))
        if command == "check":
            subparser.add_argument("--timeout", type=float, default=10)
        if command == "run":
            subparser.add_argument("-e", "--use-example", action="store_true")
            subparser.add_argument("--example", nargs="?", const="__default_example__")
    args = parser.parse_args(argv)
    if args.command == "solve" and args.attempts < 1:
        parser.error("--attempts must be at least 1")
    if args.command == "solve" and args.day is None:
        try:
            args.day = default_day()
        except ValueError as error:
            parser.error(str(error))
    if not 1 <= args.day <= 25:
        parser.error("day must be between 1 and 25")
    root = inputs.repo_root()
    year = _year(args.year)
    try:
        if args.command == "new":
            new(root, args.day, year)
        elif args.command == "fetch":
            inputs.fetch_input(year, args.day, root)
            print("input cached")
        elif args.command == "solve":
            solve(root, args.day, year, args.wait, args.no_submit, args.attempts)
        elif args.command == "submit":
            success = submit(root, args.day, args.part, args.answer, year)
            if not success:
                raise SystemExit(1)
        elif args.command == "check":
            if not check(root, args.day, year, args.part, args.timeout):
                raise SystemExit(1)
        else:
            example = args.example
            if args.use_example or example == "__default_example__":
                candidate = root / "examples" / str(year) / f"day{args.day:02d}.txt"
                if not candidate.exists():
                    raise FileNotFoundError(f"example not found: {candidate}")
                example = candidate
            run(root, args.day, year, args.part, example)
    except (FileExistsError, FileNotFoundError, RuntimeError, ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
