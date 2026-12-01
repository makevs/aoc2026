"""Graph algorithms for arbitrary hashable states."""

from collections import deque
from heapq import heappop, heappush
from itertools import count
from typing import Any, Callable


def bfs(start: Any, neighbors: Callable, goal: Any = None) -> dict[Any, int]:
    """Return unweighted distances; an optional goal stops the search early."""
    distances = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if goal is not None and node == goal:
            break
        for neighbor in neighbors(node):
            if neighbor not in distances:
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)
    return distances


def bfs_path(start: Any, neighbors: Callable, goal: Any) -> list[Any] | None:
    """Return a shortest path, or ``None`` when the goal is unreachable."""
    parents = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parents[node]
            return path[::-1]
        for neighbor in neighbors(node):
            if neighbor not in parents:
                parents[neighbor] = node
                queue.append(neighbor)
    return None


def dijkstra(start: Any, neighbors_with_cost: Callable, goal: Any = None) -> dict[Any, int | float]:
    """Return non-negative weighted distances, optionally stopping at a goal."""
    distances = {start: 0}
    order = count()
    heap = [(0, next(order), start)]
    while heap:
        distance, _, node = heappop(heap)
        if distance != distances[node]:
            continue
        if goal is not None and node == goal:
            break
        for neighbor, cost in neighbors_with_cost(node):
            new_distance = distance + cost
            if new_distance < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_distance
                heappush(heap, (new_distance, next(order), neighbor))
    return distances


def astar(start: Any, goal: Any, neighbors_with_cost: Callable, heuristic: Callable) -> int | float | None:
    """Return an A* path cost, or ``None`` when the goal is unreachable."""
    distances = {start: 0}
    order = count()
    heap = [(heuristic(start), 0, next(order), start)]
    while heap:
        _, distance, _, node = heappop(heap)
        if distance != distances[node]:
            continue
        if node == goal:
            return distance
        for neighbor, cost in neighbors_with_cost(node):
            new_distance = distance + cost
            if new_distance < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_distance
                heappush(heap, (new_distance + heuristic(neighbor), new_distance, next(order), neighbor))
    return None


def flood_fill(start: Any, neighbors: Callable, passable: Callable = lambda _: True) -> set[Any]:
    """Return all nodes reachable through passable neighbors."""
    return set(bfs(start, lambda node: (item for item in neighbors(node) if passable(item))))


def connected_components(nodes, neighbors: Callable) -> list[set[Any]]:
    """Return components; ``neighbors`` must describe an undirected graph."""
    remaining = set(nodes)
    result = []
    while remaining:
        start = remaining.pop()
        component = set(bfs(start, neighbors))
        remaining -= component
        result.append(component)
    return result


def topological_sort(nodes, edges: Callable) -> list[Any]:
    """Return a topological order, raising ``ValueError`` for cycles."""
    known = set(nodes)
    outgoing = {}
    pending = list(known)
    while pending:
        node = pending.pop()
        if node in outgoing:
            continue
        outgoing[node] = list(edges(node))
        for neighbor in outgoing[node]:
            if neighbor not in known:
                known.add(neighbor)
                pending.append(neighbor)
    indegree = {node: 0 for node in known}
    for values in outgoing.values():
        for node in values:
            indegree[node] += 1
    queue = deque(node for node, degree in indegree.items() if degree == 0)
    result = []
    while queue:
        node = queue.popleft()
        result.append(node)
        for neighbor in outgoing.get(node, []):
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)
    if len(result) != len(indegree):
        raise ValueError("graph contains a cycle")
    return result


class UnionFind:
    """Disjoint-set structure with path compression and component sizes."""

    def __init__(self, items=()) -> None:
        """Initialize singleton components for ``items``."""
        self.parent = {item: item for item in items}
        self.size = {item: 1 for item in self.parent}

    def add(self, item: Any) -> None:
        """Add ``item`` as a singleton if absent."""
        if item not in self.parent:
            self.parent[item] = item
            self.size[item] = 1

    def find(self, item: Any) -> Any:
        """Return item's representative, adding it if needed."""
        self.add(item)
        if self.parent[item] != item:
            self.parent[item] = self.find(self.parent[item])
        return self.parent[item]

    def union(self, a: Any, b: Any) -> bool:
        """Join two components and return whether they were separate."""
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a == root_b:
            return False
        if self.size[root_a] < self.size[root_b]:
            root_a, root_b = root_b, root_a
        self.parent[root_b] = root_a
        self.size[root_a] += self.size[root_b]
        return True

    def connected(self, a: Any, b: Any) -> bool:
        """Return whether two items share a component."""
        return self.find(a) == self.find(b)


def floyd_warshall(distances: dict) -> dict:
    """Return all-pairs shortest distances for a directed weighted graph."""
    result = {source: dict(row) for source, row in distances.items()}
    nodes = set(result)
    for row in result.values():
        nodes.update(row)
    for node in nodes:
        result.setdefault(node, {})[node] = 0
    for middle in nodes:
        for source in nodes:
            if middle not in result[source]:
                continue
            for target in nodes:
                if target in result[middle] and result[source][middle] + result[middle][target] < result[source].get(target, float("inf")):
                    result[source][target] = result[source][middle] + result[middle][target]
    return result


def longest_path_dag(nodes, edges: Callable, start: Any = None) -> dict:
    """Return longest weighted distances in a directed acyclic graph."""
    order = topological_sort(nodes, lambda node: (neighbor for neighbor, _ in edges(node)))
    distance = {node: float("-inf") for node in order}
    if start is None:
        distance.update({node: 0 for node in order})
    else:
        distance[start] = 0
    for node in order:
        for neighbor, cost in edges(node):
            distance[neighbor] = max(distance[neighbor], distance[node] + cost)
    return distance
