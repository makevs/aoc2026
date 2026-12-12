import subprocess
import importlib.util
import json
from pathlib import Path

import pytest

from aoc import cli
from aoc.cli import new, run


def test_new_creates_solution_and_example(tmp_path):
    (tmp_path / "solutions").mkdir()
    source = Path(__file__).parents[1] / "solutions/template.py"
    (tmp_path / "solutions/template.py").write_text(source.read_text())
    new(tmp_path, 1, 2025)
    path = tmp_path / "solutions/2025/day01.py"
    assert path.exists()
    assert (tmp_path / "examples/2025/day01.txt").exists()
    spec = importlib.util.spec_from_file_location("day", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.parse("x") == "x"


def test_new_refuses_overwrite(tmp_path):
    (tmp_path / "solutions/2025").mkdir(parents=True)
    (tmp_path / "solutions/2025/day01.py").write_text("existing")
    with pytest.raises(FileExistsError):
        new(tmp_path, 1, 2025)


def make_solution(root, body):
    path = root / "solutions/2025/day01.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    return path


def test_run_with_example_prints_answers(tmp_path, capsys):
    make_solution(tmp_path, "def parse(t): return t.split()\n"
                            "def part1(d): return len(d)\n"
                            "def part2(d): raise NotImplementedError\n")
    example = tmp_path / "ex.txt"
    example.write_text("a b c\n")
    run(tmp_path, 1, 2025, example=example)
    out = capsys.readouterr().out
    assert "part 1: 3" in out
    assert "part 2: not implemented" in out


def test_run_single_part(tmp_path, capsys):
    make_solution(tmp_path, "def parse(t): return t\n"
                            "def part1(d): return 1\n"
                            "def part2(d): return 2\n")
    example = tmp_path / "ex.txt"
    example.write_text("")
    run(tmp_path, 1, 2025, part=2, example=example)
    out = capsys.readouterr().out
    assert "part 2: 2" in out
    assert "part 1" not in out


def test_check_times_out_on_infinite_example(tmp_path, capsys):
    make_solution(
        tmp_path,
        "EXAMPLES = [(2, 'sample', 1)]\n"
        "def parse(text): return text\n"
        "def part1(data): return 1\n"
        "def part2(data):\n"
        "    while True: pass\n",
    )
    input_path = tmp_path / "inputs/2025/day01.txt"
    input_path.parent.mkdir(parents=True)
    input_path.write_text("real")

    assert cli.check(tmp_path, 1, 2025, part=2, timeout=0.2) is False
    output = capsys.readouterr().out
    assert "example 1 (part 2): FAIL (timeout after 0.2s" in output
    assert "real input (part 2): FAIL (timeout after 0.2s" in output


def test_main_missing_solution_exits_1(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli.inputs, "repo_root", lambda: tmp_path)
    with pytest.raises(SystemExit) as exc:
        cli.main(["run", "7", "--year", "2025", "-e"])
    assert exc.value.code == 1
    assert capsys.readouterr().err.strip()


def test_main_use_example_missing_file_exits_1(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli.inputs, "repo_root", lambda: tmp_path)
    make_solution(tmp_path, "def parse(t): return t\ndef part1(d): return 1\ndef part2(d): return 2\n")
    with pytest.raises(SystemExit) as exc:
        cli.main(["run", "1", "--year", "2025", "-e"])
    assert exc.value.code == 1
    assert "example not found" in capsys.readouterr().err


def test_run_parses_fresh_data_for_each_part(tmp_path, capsys):
    make_solution(tmp_path, "def parse(t): return [1]\n"
                            "def part1(d): return d.pop()\n"
                            "def part2(d): return len(d)\n")
    example = tmp_path / "ex.txt"
    example.write_text("")
    run(tmp_path, 1, 2025, example=example)
    assert "part 2: 1" in capsys.readouterr().out


def test_main_rejects_invalid_day():
    with pytest.raises(SystemExit) as exc:
        cli.main(["new", "0"])
    assert exc.value.code == 2


def test_default_day_requires_december():
    from datetime import datetime

    assert cli.default_day(datetime(2026, 12, 4)) == 4
    with pytest.raises(ValueError):
        cli.default_day(datetime(2026, 11, 30))


@pytest.mark.parametrize(("markdown", "expected"), [("Part One", 1), ("Part Two", 2)])
def test_solve_part_detection_and_codex_command(tmp_path, monkeypatch, markdown, expected):
    calls = {}
    template = tmp_path / "solutions/template.py"
    template.parent.mkdir(parents=True)
    template.write_text("# template")
    monkeypatch.setattr(cli.inputs, "fetch_input", lambda *args: "input\nlong line")
    monkeypatch.setattr(cli.inputs, "fetch_puzzle", lambda *args: f"Puzzle body {markdown}")
    monkeypatch.setattr(cli.shutil, "which", lambda _: "/usr/bin/codex")

    solution = tmp_path / "solutions/2026/day03.py"
    solution.parent.mkdir(parents=True, exist_ok=True)
    solution.write_text("EXAMPLES = [(1, 'sample', 1), (2, 'sample', 2)]\ndef parse(t): return t\ndef part1(d): return 1\ndef part2(d): return 2\n")

    def fake_run(command, **kwargs):
        calls["command"] = command
        calls["kwargs"] = kwargs
        Path(command[command.index("-o") + 1]).write_text("report")
        solution_path = tmp_path / "solutions/2026/day03.py"
        solution_path.parent.mkdir(parents=True, exist_ok=True)
        solution_path.write_text("EXAMPLES = [(1, 'sample', 1), (2, 'sample', 2)]\n"
                                  "def parse(t): return t\ndef part1(d): return 1\ndef part2(d): return 2\n")
        cached = tmp_path / "inputs/2026/day03.txt"
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text("input\nlong line")

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    monkeypatch.setattr(cli.inputs, "submit_answer", lambda *args: "That's the right answer!")
    monkeypatch.setattr(cli, "commit_solution", lambda *args: None)
    cli.solve(tmp_path, 3, 2026)
    command = calls["command"]
    assert command[:2] == ["codex", "exec"]
    assert command[command.index("-s") + 1] == "workspace-write"
    assert command[command.index("-C") + 1] == str(tmp_path)
    assert command[command.index("-o") + 1].endswith(f"part{expected}.md")
    assert "Puzzle body " + markdown in command[-1]
    assert "Full input (inputs/2026/day03.txt):\ninput\nlong line" in command[-1]
    assert "EXAMPLES" in command[-1]
    assert f"uv run aoc check 3 --year 2026 --part {expected}" in command[-1]
    assert "Do not write any other check or verification script" in command[-1]
    if expected == 2:
        assert "-c" not in command
    else:
        assert "-c" not in command
    assert f"Part {expected}: <answer> (examples ok)" in command[-1]
    assert "Current solution" in command[-1]
    assert "do not read other files or explore the repo" in command[-1]
    assert "Do not fetch anything or submit answers." in command[-1]
    assert calls["kwargs"]["stdin"] is cli.subprocess.DEVNULL
    assert calls["kwargs"]["env"]["UV_CACHE_DIR"] == str(tmp_path / ".codex-runs/uv-cache")
    assert calls["kwargs"]["env"]["PYTHONDONTWRITEBYTECODE"] == "1"


def test_solve_labels_fenced_blocks_and_teaches_example_block(tmp_path, monkeypatch):
    puzzle = "Intro\n\n```text\nfirst\n```\n\n```\nsecond\n```"
    setup_solve(tmp_path, monkeypatch, puzzle=puzzle)
    prompts = []

    def fake_run(command, **kwargs):
        prompts.append(command[-1])

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    cli.solve(tmp_path, 1, 2026, no_submit=True)
    prompt = prompts[0]
    assert "[Block 1]\n```text\nfirst\n```" in prompt
    assert "[Block 2]\n```\nsecond\n```" in prompt
    assert "`example_block(YEAR, DAY, N)`" in prompt
    assert "never retype it" in prompt
    assert "Only type out short inline examples from prose" in prompt
    assert "EXAMPLE can use `example_block` too" in prompt


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ("That's the right answer!", ("correct", None)),
        ("Not right; too high. Please wait one minute before trying again.", ("wrong", "too high")),
        ("You have 5m 0s left to wait", ("rate_limited", 300)),
        ("You have 37s left to wait", ("rate_limited", 37)),
        ("Did you already complete it?", ("already_solved", None)),
    ],
)
def test_verdict(response, expected):
    assert cli.verdict(response) == expected


def setup_solve(tmp_path, monkeypatch, puzzle="Part One\nPart Two", answers=None, responses=None):
    answers = answers or {1: "11", 2: "22"}
    responses = iter(responses or ["That's the right answer!"] * len(answers))
    (tmp_path / "solutions/2026").mkdir(parents=True, exist_ok=True)
    (tmp_path / "solutions/template.py").write_text("# template")
    (tmp_path / "solutions/2026/day01.py").write_text(
        "EXAMPLES = [(1, 'sample', " + repr(answers.get(1)) + "), (2, 'sample', " + repr(answers.get(2)) + ")]\n"
        "def parse(text): return text\n"
        f"def part1(data): return {answers.get(1)!r}\n"
        f"def part2(data): return {answers.get(2)!r}\n"
    )
    (tmp_path / "inputs/2026").mkdir(parents=True, exist_ok=True)
    (tmp_path / "inputs/2026/day01.txt").write_text("real")
    monkeypatch.setattr(cli.inputs, "fetch_input", lambda *args: "real")
    monkeypatch.setattr(cli.inputs, "fetch_puzzle", lambda *args: puzzle)
    monkeypatch.setattr(cli.shutil, "which", lambda _: "/usr/bin/codex")
    monkeypatch.setattr(cli.inputs, "submit_answer", lambda *args: next(responses))
    monkeypatch.setattr(cli.subprocess, "run", lambda *args, **kwargs: None)
    commits = []
    monkeypatch.setattr(cli, "commit_solution", lambda root, year, day, part: commits.append(part))
    return commits


def test_commit_solution_commits_only_changed_solution(tmp_path, capsys):
    git = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run([*git[:3], "config", "user.name", "t"], check=True)
    subprocess.run([*git[:3], "config", "user.email", "t@t"], check=True)
    solution = tmp_path / "solutions/2026/day01.py"
    solution.parent.mkdir(parents=True)
    solution.write_text("x = 1\n")
    (tmp_path / "other.txt").write_text("untouched\n")
    cli.commit_solution(tmp_path, 2026, 1, 1)
    cli.commit_solution(tmp_path, 2026, 1, 1)  # nothing changed: no second commit
    log = subprocess.run([*git[:3], "log", "--format=%s"], capture_output=True, text=True).stdout.split("\n")
    assert [line for line in log if line] == ["Solve 2026 day 1 part 1"]
    status = subprocess.run([*git[:3], "status", "--porcelain"], capture_output=True, text=True).stdout
    assert "other.txt" in status


def test_solve_submits_both_parts(tmp_path, monkeypatch, capsys):
    commits = setup_solve(tmp_path, monkeypatch, puzzle="Part One")
    puzzle_calls = iter(["Part One", "Part One\nPart Two"])
    monkeypatch.setattr(cli.inputs, "fetch_puzzle", lambda *args: next(puzzle_calls))
    cli.solve(tmp_path, 1, 2026)
    assert "part 1: submitting 11" in capsys.readouterr().out
    log = json.loads((tmp_path / ".codex-runs/2026-day01-submissions.json").read_text())
    assert [(row["part"], row["kind"]) for row in log] == [(1, "correct"), (2, "correct")]
    assert commits == [1, 2]


def test_solve_final_day_part_two_submits_zero_without_codex(tmp_path, monkeypatch, capsys):
    (tmp_path / "solutions/2026").mkdir(parents=True)
    solution = tmp_path / "solutions/2026/day12.py"
    solution.write_text("def parse(text): return text\ndef part1(data): return 1\ndef part2(data): raise NotImplementedError\n")
    submitted = []
    monkeypatch.setattr(cli.inputs, "fetch_input", lambda *args: "real")
    monkeypatch.setattr(cli.inputs, "fetch_puzzle", lambda *args: "Part One\nPart Two")
    monkeypatch.setattr(cli.shutil, "which", lambda _: None)
    monkeypatch.setattr(cli.inputs, "submit_answer", lambda *args: submitted.append(args) or "That's the right answer!")
    monkeypatch.setattr(cli.subprocess, "run", lambda *args, **kwargs: pytest.fail("Codex must not run"))
    commits = []
    monkeypatch.setattr(cli, "commit_solution", lambda *args: commits.append(args))

    cli.solve(tmp_path, 12, 2026)

    assert submitted == [(2026, 12, 2, "0", tmp_path)]
    assert commits == []
    assert "That's the right answer!" in capsys.readouterr().out
    log = json.loads((tmp_path / ".codex-runs/2026-day12-submissions.json").read_text())
    assert log == [{"part": 2, "answer": "0", "kind": "correct", "detail": None}]


def test_solve_non_final_day_part_two_still_runs_codex(tmp_path, monkeypatch):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One\nPart Two")
    prompts = []

    def fake_run(command, **kwargs):
        prompts.append(command[-1])

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    cli.solve(tmp_path, 1, 2026, no_submit=True)

    assert len(prompts) == 1
    assert "Solve Advent of Code 2026 day 1 part 2" in prompts[0]


def test_solve_wrong_then_correct_reprompts(tmp_path, monkeypatch, capsys):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One", responses=["too high", "That's the right answer!"])
    prompts = []
    commands = []
    runs = 0

    def fake_run(command, **kwargs):
        nonlocal runs
        commands.append(command)
        prompts.append(command[-1])
        runs += 1
        if runs > 1:
            (tmp_path / "solutions/2026/day01.py").write_text(
                "EXAMPLES = [(1, 'sample', '12'), (2, 'sample', '22')]\n"
                "def parse(text): return text\ndef part1(data): return '12'\ndef part2(data): return '22'\n"
            )

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    cli.solve(tmp_path, 1, 2026)
    assert len(prompts) == 2
    assert "previous answer 11" in prompts[1]
    assert "11" in prompts[1]
    assert 'model_reasoning_effort="high"' in commands[1]


def test_solve_computes_real_answer_once_per_attempt(tmp_path, monkeypatch):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One")
    original = cli.compute_answer
    real_calls = []

    def counted(root, year, day, part, text):
        if text == "real":
            real_calls.append((part, text))
        return original(root, year, day, part, text)

    monkeypatch.setattr(cli, "compute_answer", counted)
    cli.solve(tmp_path, 1, 2026, no_submit=True)
    assert real_calls == [(1, "real")]


def test_solve_repeated_rejected_answer_explains_core_assumption(tmp_path, monkeypatch):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One", responses=["too high"])
    log_path = tmp_path / ".codex-runs/2026-day01-submissions.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps([{"part": 1, "answer": "11", "kind": "wrong", "detail": "too low"}]))
    prompts = []
    commands = []

    def fake_run(command, **kwargs):
        commands.append(command)
        prompts.append(command[-1])
    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    with pytest.raises(SystemExit):
        cli.solve(tmp_path, 1, 2026, attempts=2)
    assert len(prompts) == 2
    assert "Your new attempt produced 11 again, which was already rejected. Your approach is wrong, not a detail: re-read the puzzle text and question your core assumption." in prompts[1]
    assert all('model_reasoning_effort="high"' in command for command in commands)


def test_solve_never_resubmits_logged_wrong(tmp_path, monkeypatch):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One", responses=["That's the right answer!"])
    log_path = tmp_path / ".codex-runs/2026-day01-submissions.json"
    log_path.parent.mkdir(parents=True)
    log_path.write_text(json.dumps([{"part": 1, "answer": "11", "kind": "wrong", "detail": "too low"}]))
    submitted = []
    monkeypatch.setattr(cli.inputs, "submit_answer", lambda *args: submitted.append(args))
    with pytest.raises(SystemExit) as exc:
        cli.solve(tmp_path, 1, 2026, attempts=1)
    assert exc.value.code == 1
    assert submitted == []


def test_solve_rate_limit_waits_and_resubmits_same_answer(tmp_path, monkeypatch):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One", responses=["You gave an answer too recently; you have 37s left to wait", "That's the right answer!"])
    sleeps = []
    monkeypatch.setattr(cli.time, "sleep", sleeps.append)
    cli.solve(tmp_path, 1, 2026)
    assert sleeps == [38]


def test_solve_no_submit_prints_answer(tmp_path, monkeypatch, capsys):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One")
    submitted = []
    monkeypatch.setattr(cli.inputs, "submit_answer", lambda *args: submitted.append(args))
    cli.solve(tmp_path, 1, 2026, no_submit=True)
    assert capsys.readouterr().out.strip().endswith("11")
    assert submitted == []


def test_solve_attempts_exhausted_exits_one(tmp_path, monkeypatch):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One", responses=["too high", "too high"])
    with pytest.raises(SystemExit) as exc:
        cli.solve(tmp_path, 1, 2026, attempts=2)
    assert exc.value.code == 1


def test_check_matches_examples_and_reads_cached_input(tmp_path, capsys):
    make_solution(tmp_path,
                  "EXAMPLES = [(1, 'a b', 2)]\n"
                  "def parse(text): return text.split()\n"
                  "def part1(data): return len(data)\n"
                  "def part2(data): return 0\n")
    cached = tmp_path / "inputs/2025/day01.txt"
    cached.parent.mkdir(parents=True)
    cached.write_text("x y z\n")
    assert cli.check(tmp_path, 1, 2025, 1)
    output = capsys.readouterr().out
    assert "example 1 (part 1): got 2 / expected 2  OK" in output
    assert "real input (part 1): 3 (" in output


def test_check_mismatch_and_no_examples_fail(tmp_path, capsys):
    make_solution(tmp_path,
                  "EXAMPLES = [(1, 'sample', 2)]\n"
                  "def parse(text): return text\n"
                  "def part1(data): return 1\n"
                  "def part2(data): return 0\n")
    cached = tmp_path / "inputs/2025/day01.txt"
    cached.parent.mkdir(parents=True)
    cached.write_text("real")
    assert not cli.check(tmp_path, 1, 2025, 1)
    assert "FAIL" in capsys.readouterr().out
    make_solution(tmp_path,
                  "EXAMPLES = []\ndef parse(text): return text\n"
                  "def part1(data): return 1\ndef part2(data): return 0\n")
    assert not cli.check(tmp_path, 1, 2025, 1)
    assert "no EXAMPLES for part 1" in capsys.readouterr().out


def test_solve_does_not_submit_when_example_gate_fails(tmp_path, monkeypatch, capsys):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One")
    submitted = []
    monkeypatch.setattr(cli.inputs, "submit_answer", lambda *args: submitted.append(args))
    # The helper's declared expected answer is changed to force a deterministic gate failure.
    solution = tmp_path / "solutions/2026/day01.py"
    solution.write_text(solution.read_text().replace("(1, 'sample', '11')", "(1, 'sample', 'wrong')"))
    with pytest.raises(SystemExit) as exc:
        cli.solve(tmp_path, 1, 2026, attempts=1)
    assert exc.value.code == 1
    assert submitted == []
    assert "expected wrong  FAIL" in capsys.readouterr().out


def test_solve_check_failure_quotes_codex_conclusion(tmp_path, monkeypatch):
    setup_solve(tmp_path, monkeypatch, puzzle="Part One")
    solution = tmp_path / "solutions/2026/day01.py"
    solution.write_text(solution.read_text().replace("(1, 'sample', '11')", "(1, 'sample', 'wrong')"))
    prompts = []

    def fake_run(command, **kwargs):
        prompts.append(command[-1])
        output = Path(command[command.index("-o") + 1])
        assert not output.exists()  # stale report from the previous attempt was removed
        output.write_text("Part 1: unresolved (input never defines Q)\n")

    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    with pytest.raises(SystemExit):
        cli.solve(tmp_path, 1, 2026, attempts=2)
    assert len(prompts) == 2
    assert "Your last run ended with 'Part 1: unresolved (input never defines Q)'" in prompts[1]
    assert "the real input always has one" in prompts[1]
    assert "Your last run ended" not in prompts[0]
    assert "First compare any hand-typed example input with the puzzle text" in prompts[1]
    assert "use example_block instead of retyping" in prompts[1]
    assert "if the inputs match, re-read the puzzle and question the core assumption." in prompts[1]
    assert "real input always has one" in prompts[1]
