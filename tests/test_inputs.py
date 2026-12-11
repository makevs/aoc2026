from datetime import datetime, timezone

import pytest

from aoc import inputs


def no_network(*args, **kwargs):
    raise AssertionError("network access attempted")


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def read(self):
        return self.body.encode()


@pytest.fixture
def clean_env(tmp_path, monkeypatch):
    monkeypatch.delenv("AOC_SESSION", raising=False)
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    return home


def test_cached_input_skips_network(tmp_path, monkeypatch):
    path = inputs.input_path(2026, 1, tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text("x\n")
    monkeypatch.setattr(inputs, "urlopen", no_network)
    assert inputs.fetch_input(2026, 1, tmp_path) == "x"


def test_download_caches_and_sends_headers(tmp_path, monkeypatch, clean_env):
    monkeypatch.setenv("AOC_SESSION", "abc")
    seen = {}

    def fake_urlopen(request):
        seen["url"] = request.full_url
        seen["cookie"] = request.get_header("Cookie")
        seen["agent"] = request.get_header("User-agent")
        return FakeResponse("1 2 3\n")

    monkeypatch.setattr(inputs, "urlopen", fake_urlopen)
    assert inputs.fetch_input(2020, 5, tmp_path) == "1 2 3"
    assert seen["url"] == "https://adventofcode.com/2020/day/5/input"
    assert seen["cookie"] == "session=abc"
    assert seen["agent"] == "aoc-tests <tests@example.com>"
    assert inputs.input_path(2020, 5, tmp_path).read_text() == "1 2 3"


def test_locked_day_raises(tmp_path, monkeypatch, clean_env):
    monkeypatch.setattr(inputs, "urlopen", no_network)
    with pytest.raises(RuntimeError, match="not unlocked"):
        inputs.fetch_input(2999, 1, tmp_path)


def test_unlock_time_is_midnight_eastern():
    assert not inputs._unlocked(2026, 1, datetime(2026, 12, 1, 4, 59, tzinfo=timezone.utc))
    assert inputs._unlocked(2026, 1, datetime(2026, 12, 1, 5, 0, tzinfo=timezone.utc))


def test_token_precedence(tmp_path, monkeypatch, clean_env):
    config = clean_env / ".config/aocd/token"
    config.parent.mkdir(parents=True)
    config.write_text("from-config\n")
    assert inputs.session_token(tmp_path) == "from-config"
    (tmp_path / ".aoc_session").write_text("from-repo\n")
    assert inputs.session_token(tmp_path) == "from-repo"
    monkeypatch.setenv("AOC_SESSION", "from-env")
    assert inputs.session_token(tmp_path) == "from-env"


def test_missing_token_raises(tmp_path, clean_env):
    with pytest.raises(RuntimeError):
        inputs.session_token(tmp_path)


def test_puzzle_cache_refetches_until_part_two(tmp_path, monkeypatch):
    path = inputs.puzzle_path(2026, 1, tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text("Part One")
    calls = []

    def fake_urlopen(request):
        calls.append(request.full_url)
        return FakeResponse('<article class="day-desc"><h2>--- Day 1 ---</h2><p>Part Two</p></article>')

    monkeypatch.setattr(inputs, "urlopen", fake_urlopen)
    monkeypatch.setattr(inputs, "session_token", lambda root: "token")
    monkeypatch.setattr(inputs, "_unlocked", lambda *args: True)
    assert "Part Two" in inputs.fetch_puzzle(2026, 1, tmp_path)
    assert len(calls) == 1
    inputs.fetch_puzzle(2026, 1, tmp_path)
    assert len(calls) == 1


def test_html_to_markdown_realistic_snippet():
    html = """<html><head><script>var nav = 1;</script></head><body><header><h1>Advent of Code</h1></header>
    <main><article class="day-desc"><h2>--- Day 1: Example ---</h2><p>Use <em>carefully</em> and <code>x &lt; 3</code>.</p>
    <pre><code>if x &lt; 3:
    print("&amp;")</code></pre><ul><li>first</li><li><strong>second</strong></li></ul></article>
    <p>Your puzzle answer was <code>42</code>.</p>
    <article class="day-desc"><h2 id="part2">--- Part Two ---</h2><p>More.</p></article>
    <p>To play, please identify yourself</p></main></body></html>"""
    markdown = inputs.html_to_markdown(html)
    assert markdown.startswith("## --- Day 1: Example ---")
    assert "Use *carefully* and `x < 3`." in markdown
    assert 'if x < 3:\n    print("&")' in markdown
    assert "- first\n- **second**" in markdown
    assert "## --- Part Two ---\n\nMore." in markdown
    for junk in ("var nav", "Advent of Code", "Your puzzle answer", "identify yourself"):
        assert junk not in markdown


def test_html_to_markdown_suppresses_emphasis_inside_pre_and_keeps_prose_emphasis():
    html = '<article class="day-desc"><p><em>outside</em></p><pre><code>#<em>@</em><strong><i>+</i></strong>#</code></pre><p><strong>after</strong></p><pre>tail</pre></article>'
    markdown = inputs.html_to_markdown(html)
    assert "*outside*" in markdown
    assert "#@+#" in markdown
    assert "**after**" in markdown
    assert "```\ntail\n```" in markdown
    assert "\n``` \n\n" not in markdown


def test_example_block_preserves_content_and_validates_number(tmp_path):
    from aoc import example_block

    path = tmp_path / "puzzles/2026/day10.md"
    path.parent.mkdir(parents=True)
    path.write_text("Intro\n\n```\n  first\n\nlast\n``` \n\n```text\nsecond\n```\n")
    assert example_block(2026, 10, 1, tmp_path) == "  first\n\nlast"
    assert example_block(2026, 10, 2, tmp_path) == "second"
    for number in (0, 3):
        with pytest.raises(ValueError, match="out of range"):
            example_block(2026, 10, number, tmp_path)


def test_example_block_missing_cache_is_clear(tmp_path):
    with pytest.raises(FileNotFoundError, match="cached puzzle not found"):
        inputs.example_block(2026, 10, 1, tmp_path)


@pytest.mark.parametrize(
    ("response", "verdict"),
    [
        ("That's the right answer!", "correct"),
        (
            "That's not the right answer; your answer is too high. Please wait one minute before trying again.",
            "wrong (too high)",
        ),
        ("That's not the right answer. Please wait one minute before trying again.", "wrong"),
        ("That's not the right answer; your answer is too low.", "wrong (too low)"),
        ("You gave an answer too recently; you have 5m 0s left to wait.", "rate-limited: 5m 0s left"),
        ("You don't seem to be solving the right level. Did you already complete it?", "already solved"),
    ],
)
def test_submit_verdicts(tmp_path, monkeypatch, capsys, response, verdict):
    monkeypatch.setattr(inputs, "submit_answer", lambda *args: response)
    success = __import__("aoc.cli", fromlist=["submit"]).submit(tmp_path, 1, 2, "42", 2026)
    assert ("correct" if success else capsys.readouterr().out.splitlines()[0]) == verdict


@pytest.mark.parametrize("value", [None, "", "aoc-toolkit (python urllib)"])
def test_user_agent_requires_contact(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("AOC_USER_AGENT")
    else:
        monkeypatch.setenv("AOC_USER_AGENT", value)
    with pytest.raises(RuntimeError, match="AOC_USER_AGENT"):
        inputs.user_agent()


def test_token_file_ignores_comments(tmp_path, clean_env):
    (tmp_path / ".aoc_session").write_text("# comment\n\n  abc123  \n")
    assert inputs.session_token(tmp_path) == "abc123"


def test_token_file_placeholder_only_comments_raises(tmp_path, clean_env):
    (tmp_path / ".aoc_session").write_text("# only comments\n")
    with pytest.raises(RuntimeError, match="exactly one"):
        inputs.session_token(tmp_path)


def test_unedited_example_raises(tmp_path, clean_env):
    example = inputs.repo_root() / ".aoc_session.example"
    (tmp_path / ".aoc_session").write_text(example.read_text())
    with pytest.raises(RuntimeError, match="exactly one"):
        inputs.session_token(tmp_path)
