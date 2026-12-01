from aoc.util import *
def test_util():
    assert list(sliding_window([1,2,3],2))==[(1,2),(2,3)]
    assert list(pairwise([1,2,3]))==[(1,2),(2,3)]
    assert flatten([[1],[2,3]])==[1,2,3]
    assert counter_most_common("aba",1)==[("a",2)]
    with timer() as t: pass
    assert t.elapsed >= 0 and sign(-2)==-1


def test_print_grid_accepts_generator(capsys):
    from aoc.util import print_grid
    print_grid(p for p in [(0, 0), (1, 1)])
    assert capsys.readouterr().out == "#.\n.#\n"
