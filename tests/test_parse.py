from aoc.parse import chunks, floats, grid, ints, lines, paragraphs, uints, words


def test_parse_normal_and_edge_cases():
    assert ints("-2 +3 4") == [-2, 3, 4]
    assert ints("3-4") == [3, -4]
    assert uints("-2 +3") == [2, 3]
    assert floats("-1.5 .25") == [-1.5, 0.25]
    assert lines("a\nb\n") == ["a", "b"]
    assert paragraphs("a\n\nb\n") == ["a", "b"]
    assert paragraphs("a\n\n") == ["a"]
    assert words("a b") == ["a", "b"]
    assert list(chunks(range(5), 2)) == [[0, 1], [2, 3], [4]]


def test_grid_parse():
    assert str(grid("ab\ncd\n")) == "ab\ncd"
