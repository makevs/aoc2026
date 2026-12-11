"""Download and cache Advent of Code inputs."""

from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen


def user_agent() -> str:
    """Return ``AOC_USER_AGENT``; AoC asks automated tools to include a contact, so require an email."""
    agent = os.getenv("AOC_USER_AGENT", "").strip()
    if "@" not in agent:
        raise RuntimeError(
            'AOC_USER_AGENT must be set with a contact email, e.g. "github.com/you/repo by you <you@example.com>"'
        )
    return agent


def repo_root() -> Path:
    """Return the repository root containing the ``aoc`` package."""
    return Path(__file__).resolve().parent.parent


def input_path(year: int, day: int, root=None) -> Path:
    """Return the cached input path under ``root`` or the repository root."""
    base = Path(root) if root is not None else repo_root()
    return base / "inputs" / str(year) / f"day{day:02d}.txt"


def puzzle_path(year: int, day: int, root=None) -> Path:
    """Return the cached puzzle statement path."""
    base = Path(root) if root is not None else repo_root()
    return base / "puzzles" / str(year) / f"day{day:02d}.md"


class _PuzzleParser(HTMLParser):
    """Convert AoC article HTML into readable Markdown."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0  # nesting depth inside <article class="day-desc">; 0 means outside
        self.parts = []
        self.stack = []
        self.pre = False
        self.code = False
        self.heading = False
        self.list_item = False
        self.block_open = False

    def handle_starttag(self, tag, attrs):
        if tag == "article" and "day-desc" in (dict(attrs).get("class") or "").split():
            self.depth = 1
            self._newline(2)
            return
        if not self.depth:
            return
        if tag not in ("br", "img", "input", "hr"):
            self.depth += 1
        if tag == "h2":
            self._newline(2)
            self.heading = True
            self.parts.append("## ")
            self.stack.append((tag, "\n\n"))
        elif tag == "pre":
            self._newline(2)
            self.parts.append("```\n")
            self.pre = True
            self.stack.append((tag, "\n```"))
        elif tag == "code":
            if not self.pre:
                self.parts.append("`")
                self.stack.append((tag, "`"))
            else:
                self.stack.append((tag, ""))
        elif tag in ("em", "i"):
            marker = "" if self.pre else "*"
            self.parts.append(marker)
            self.stack.append((tag, marker))
        elif tag in ("strong", "b"):
            marker = "" if self.pre else "**"
            self.parts.append(marker)
            self.stack.append((tag, marker))
        elif tag == "ul":
            self._newline(2)
            self.stack.append((tag, "\n\n"))
        elif tag == "li":
            self._newline(1)
            self.parts.append("- ")
            self.list_item = True
            self.stack.append((tag, ""))
        elif tag == "p":
            self._newline(2)
            self.stack.append((tag, "\n\n"))
        elif tag == "a":
            self.stack.append((tag, ""))
        elif tag == "br":
            self.parts.append("\n")
        else:
            self.stack.append((tag, ""))

    def handle_endtag(self, tag):
        if not self.depth:
            return
        self.depth -= 1
        if not self.depth:
            return
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                _, ending = self.stack.pop(index)
                self.parts.append(ending)
                if tag == "pre":
                    self.pre = False
                elif tag == "h2":
                    self.heading = False
                elif tag == "li":
                    self.list_item = False
                break

    def handle_data(self, data):
        if not self.depth:
            return
        if self.pre:
            self.parts.append(data)
        else:
            text = re.sub(r"\s+", " ", data)
            at_line_start = not self.parts or self.parts[-1].endswith("\n")
            if text.strip() or (text and not at_line_start):
                self.parts.append(text)

    def _newline(self, count):
        current = "".join(self.parts)
        trailing = len(current) - len(current.rstrip("\n"))
        needed = max(0, count - trailing)
        if current and needed:
            self.parts.append("\n" * needed)

    def markdown(self):
        return "".join(self.parts).strip()


def html_to_markdown(document: str) -> str:
    """Extract puzzle articles and render their basic structure as Markdown."""
    parser = _PuzzleParser()
    parser.feed(document)
    return parser.markdown()


def _fenced_blocks(markdown: str):
    """Yield fenced block matches, shared by extraction and prompt labeling."""
    return re.finditer(r"(?m)^```[^\n]*\n(.*?)^```[^\n]*(?:\n|$)", markdown, re.DOTALL)


def example_block(year: int, day: int, n: int, root=None) -> str:
    """Return the 1-based nth fenced block from a cached puzzle statement."""
    path = puzzle_path(year, day, root)
    if not path.exists():
        raise FileNotFoundError(f"cached puzzle not found: {path}")
    blocks = list(_fenced_blocks(path.read_text()))
    if n < 1 or n > len(blocks):
        raise ValueError(f"example block {n} out of range; puzzle has {len(blocks)} fenced block(s)")
    return blocks[n - 1].group(1).rstrip("\n")


def _label_fenced_blocks(markdown: str) -> str:
    """Add block numbers for the solve prompt without changing cached text."""
    blocks = list(_fenced_blocks(markdown))
    for number, block in reversed(list(enumerate(blocks, 1))):
        markdown = markdown[:block.start()] + f"[Block {number}]\n" + markdown[block.start():]
    return markdown


def fetch_puzzle(year: int, day: int, root=None) -> str:
    """Read a complete cached puzzle or fetch and cache the statement."""
    if not 1 <= day <= 25:
        raise ValueError("day must be between 1 and 25")
    path = puzzle_path(year, day, root)
    if path.exists():
        cached = path.read_text()
        if "Part Two" in cached:
            return cached
    if not _unlocked(year, day):
        raise RuntimeError(f"day {day} is not unlocked yet")
    request = Request(
        f"https://adventofcode.com/{year}/day/{day}",
        headers={
            "Cookie": f"session={session_token(root)}",
            "User-Agent": user_agent(),
        },
    )
    markdown = html_to_markdown(urlopen(request).read().decode())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markdown)
    return markdown


def submit_answer(year: int, day: int, part: int, answer: str, root=None) -> str:
    """Submit an answer and return the human-readable response text."""
    from urllib.parse import urlencode

    request = Request(
        f"https://adventofcode.com/{year}/day/{day}/answer",
        data=urlencode({"level": part, "answer": answer}).encode(),
        headers={
            "Cookie": f"session={session_token(root)}",
            "User-Agent": user_agent(),
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    parser = _ResponseParser()
    parser.feed(urlopen(request).read().decode())
    return " ".join("".join(parser.parts).split())


class _ResponseParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.in_article = False

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.in_article = True

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False

    def handle_data(self, data):
        if self.in_article:
            self.parts.append(data)


def session_token(root=None) -> str:
    """Return the session token using env, repo, then user config precedence."""
    token = os.getenv("AOC_SESSION")
    if token:
        return token.strip()
    base = Path(root) if root is not None else repo_root()
    for path in (base / ".aoc_session", Path.home() / ".config/aocd/token"):
        if path.is_file():
            values = [line.strip() for line in path.read_text().splitlines()]
            values = [line for line in values if line and not line.startswith("#")]
            if len(values) != 1 or values[0] == "paste-your-session-cookie-here":
                raise RuntimeError(f"{path} must contain exactly one session token line (your cookie value)")
            return values[0]
    raise RuntimeError("No session token; set AOC_SESSION or copy .aoc_session.example to .aoc_session")


def _unlocked(year: int, day: int, now=None) -> bool:
    """Return whether a puzzle is unlocked at the supplied UTC instant."""
    current = now or datetime.now(timezone.utc)
    unlock = datetime(year, 12, day, tzinfo=timezone(timedelta(hours=-5))).astimezone(timezone.utc)
    return current >= unlock


def fetch_input(year: int, day: int, root=None) -> str:
    """Read a cached input or download and cache it; locked days raise ``RuntimeError``."""
    if not 1 <= day <= 25:
        raise ValueError("day must be between 1 and 25")
    path = input_path(year, day, root)
    if path.exists():
        return path.read_text().rstrip("\n")
    if not _unlocked(year, day):
        raise RuntimeError(f"day {day} is not unlocked yet")
    request = Request(
        f"https://adventofcode.com/{year}/day/{day}/input",
        headers={
            "Cookie": f"session={session_token(root)}",
            "User-Agent": user_agent(),
        },
    )
    data = urlopen(request).read().decode().rstrip("\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data)
    return data
