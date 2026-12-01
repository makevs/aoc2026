from aoc.grid import Grid, sparse_grid


def test_grid_access_and_transformations():
    grid = Grid(["ab", "cd"])
    assert grid.rows == 2
    assert grid.cols == 2
    assert grid[(1, 0)] == "c"
    assert grid.find("d") == (1, 1)
    assert list(grid.neighbors4((0, 0))) == [(0, 1), (1, 0)]
    assert str(grid.rotate()) == "ca\ndb"
    assert sparse_grid(".#") == {(0, 1): "#"}


def test_grid_mutation_copy_and_bounds():
    grid = Grid.from_text("ab\ncd\n")
    grid[(0, 0)] = "x"
    copy = grid.copy()
    copy[(0, 1)] = "y"
    assert grid[(0, 1)] == "b"
    assert (1, 1) in grid
    assert (2, 0) not in grid
