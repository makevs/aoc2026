import pytest
from aoc.graph import *


def test_searches_and_undirected_components():
    neighbors = lambda node: [node + 1] if node < 3 else []
    assert bfs(0, neighbors, 9) == {0: 0, 1: 1, 2: 2, 3: 3}
    assert bfs_path(0, neighbors, 3) == [0, 1, 2, 3]
    assert bfs_path(0, neighbors, 9) is None
    assert flood_fill(0, neighbors) == {0, 1, 2, 3}
    undirected = {0: {1}, 1: {0}, 2: set(), 3: set()}
    components = connected_components(undirected, undirected.get)
    assert {frozenset(component) for component in components} == {frozenset({0, 1}), frozenset({2}), frozenset({3})}


def test_weighted_searches_do_not_take_greedy_path():
    edges = {"s": [("a", 1), ("b", 4)], "a": [("g", 10)], "b": [("g", 1)], "g": []}
    assert dijkstra("s", edges.get, "g")["g"] == 5
    assert astar("s", "g", edges.get, lambda _: 0) == 5


def test_other_graphs():
    assert topological_sort([1, 2], lambda x: {1: [2], 2: []}[x]) == [1, 2]
    with pytest.raises(ValueError):
        topological_sort([1], lambda _: [1])
    union_find = UnionFind()
    union_find.union("a", "b")
    union_find.union("b", "c")
    assert union_find.connected("a", "c")
    assert union_find.size[union_find.find("a")] == 3
    assert floyd_warshall({"a": {"b": 2}, "b": {}})["a"]["a"] == 0
    assert longest_path_dag([1, 2], lambda x: {1: [(2, 3)], 2: []}[x])[2] == 3


def test_astar_matches_dijkstra_on_weighted_grid():
    from aoc.grid import Grid, manhattan

    g = Grid.from_text("1163751\n1381373\n2136511\n3694931\n7463417\n1319128\n1359912\n")
    goal = (g.rows - 1, g.cols - 1)

    def moves(p):
        return [(q, int(g[q])) for q in g.neighbors4(p)]

    dist = dijkstra((0, 0), moves, goal)[goal]
    assert astar((0, 0), goal, moves, lambda p: manhattan(p, goal)) == dist
    assert dist == dijkstra((0, 0), moves)[goal] == 28  # early-stop agrees with full search


def test_dijkstra_unreachable_goal_absent():
    assert "z" not in dijkstra("a", lambda n: [], "z")
