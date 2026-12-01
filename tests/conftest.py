import pytest


@pytest.fixture(autouse=True)
def aoc_user_agent(monkeypatch):
    """Requests need a contact User-Agent; give every test a valid one."""
    monkeypatch.setenv("AOC_USER_AGENT", "aoc-tests <tests@example.com>")


@pytest.fixture(autouse=True)
def aoc_session(monkeypatch):
    """Never let tests read the real session token from the machine."""
    monkeypatch.setenv("AOC_SESSION", "test-token")
