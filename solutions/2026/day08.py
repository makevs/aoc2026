"""Starting point for an Advent of Code solution."""

EXAMPLE = """Seed: abcde
Password start: 60
Password length: 8"""

EXAMPLES: list[tuple[int, str, object]] = [
    (1, EXAMPLE, "dceacbed"),
]


def parse(text: str):
    """Parse puzzle text and return data consumed by both parts."""
    lines = text.splitlines()
    seed = lines[0].split(": ", 1)[1]
    password_start = int(lines[1].split(": ", 1)[1])
    password_length = int(lines[2].split(": ", 1)[1])
    return seed, password_start, password_length


def part1(data):
    """Solve part one for parsed data and return its answer."""
    seed, password_start, password_length = data
    letters = list(seed)
    step = 1
    while len(letters) < password_start + password_length - 1:
        letters.extend(reversed(letters[step - 1 : step - 1 + step]))
        step += 1
    return "".join(letters[password_start - 1 : password_start - 1 + password_length])


def part2(data):
    """Solve part two for parsed data and return its answer."""
    raise NotImplementedError


if __name__ == "__main__":
    for number, solve in ((1, part1), (2, part2)):
        try:
            print(f"part {number}:", solve(parse(EXAMPLE)))
        except NotImplementedError:
            print(f"part {number}: not implemented")
