from aoc.ranges import *
def test_ranges():
    assert merge_intervals([(1,3),(3,5),(8,9)])==[(1,5),(8,9)]
    assert interval_intersection((1,3),(3,4)) is None
    assert subtract_interval((1,10),(3,7))==[(1,3),(7,10)]
    assert total_covered([(1,3),(2,5)])==4
