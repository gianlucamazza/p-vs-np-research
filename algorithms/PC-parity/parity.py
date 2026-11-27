"""Binary parity constraints on the edges of an explicitly listed simple graph."""

from bisect import bisect_left
from collections import deque
from dataclasses import dataclass

Edge = tuple[int, int, int]


@dataclass(frozen=True)
class Potential:
    """Unlisted vertices have value zero. The solution count is 2**components."""

    values: tuple[tuple[int, int], ...]
    components: int


@dataclass(frozen=True)
class Conflict:
    edge_cycle: tuple[int, ...]


@dataclass
class Work:
    active_vertices: int = 0
    roots_started: int = 0
    vertices_dequeued: int = 0
    adjacency_entries_read: int = 0
    certificate_tree_edges: int = 0


def encoded_bits(n: int, edges: tuple[Edge, ...]) -> int:
    """Gamma(n+1), gamma(m+1), then two fixed-width endpoints and one sign."""
    m = len(edges)
    width = max(1, (n - 1).bit_length())
    return 2 * (n + 1).bit_length() - 1 + 2 * (m + 1).bit_length() - 1 + m * (2 * width + 1)


def _coordinates(n: int, edges: tuple[Edge, ...]) -> list[int]:
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative vertex count")
    pairs = []
    endpoints = []
    for u, v, sign in edges:
        if any(type(i) is not int for i in (u, v, sign)):
            raise ValueError("endpoints and signs must be integers")
        if min(u, v) < 0 or max(u, v) >= n or u == v or sign not in (0, 1):
            raise ValueError("expected a loop-free edge with endpoints in range and a binary sign")
        pairs.append((min(u, v), max(u, v)))
        endpoints.extend((u, v))
    pairs.sort()
    if any(a == b for a, b in zip(pairs, pairs[1:])):
        raise ValueError("a simple graph cannot repeat a vertex pair")
    endpoints.sort()
    return [v for i, v in enumerate(endpoints) if i == 0 or endpoints[i - 1] != v]


def _tree_path(u: int, v: int, depth: list[int], parent: list[int], edge_to_parent: list[int]) -> list[int]:
    left = []
    right = []
    while depth[u] > depth[v]:
        left.append(edge_to_parent[u])
        u = parent[u]
    while depth[v] > depth[u]:
        right.append(edge_to_parent[v])
        v = parent[v]
    while u != v:
        left.append(edge_to_parent[u])
        right.append(edge_to_parent[v])
        u, v = parent[u], parent[v]
    return left + right[::-1]


def solve(n: int, edges: tuple[Edge, ...]) -> tuple[Potential | Conflict, Work]:
    """Solve x[u] xor x[v] == sign, preserving input edge indices in conflicts."""
    names = _coordinates(n, edges)
    size = len(names)
    neighbors: list[list[tuple[int, int, int]]] = [[] for _ in names]
    for edge_id, (u, v, sign) in enumerate(edges):
        a, b = bisect_left(names, u), bisect_left(names, v)
        neighbors[a].append((b, sign, edge_id))
        neighbors[b].append((a, sign, edge_id))
    work = Work(active_vertices=size)
    value = [-1] * size
    parent = [-1] * size
    parent_edge = [-1] * size
    depth = [0] * size
    for root in range(size):
        if value[root] >= 0:
            continue
        work.roots_started += 1
        value[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            work.vertices_dequeued += 1
            for v, sign, edge_id in neighbors[u]:
                work.adjacency_entries_read += 1
                expected = value[u] ^ sign
                if value[v] < 0:
                    value[v] = expected
                    parent[v] = u
                    parent_edge[v] = edge_id
                    depth[v] = depth[u] + 1
                    queue.append(v)
                elif value[v] != expected:
                    path = _tree_path(u, v, depth, parent, parent_edge)
                    work.certificate_tree_edges = len(path)
                    return Conflict(tuple(path + [edge_id])), work
    # Isolates are represented by their count; allocation depends on edges, not on n.
    return Potential(tuple(zip(names, value)), n - size + work.roots_started), work


def validate(n: int, edges: tuple[Edge, ...], certificate: Potential | Conflict) -> bool:
    """Check a certificate by direct evaluation; use disjoint sets for the count."""
    if isinstance(certificate, Potential):
        values = dict(certificate.values)
        if len(values) != len(certificate.values):
            return False
        if any(type(v) is not int or v < 0 or v >= n or bit not in (0, 1) for v, bit in values.items()):
            return False
        parent = {}

        def find(v: int) -> int:
            parent.setdefault(v, v)
            while v != parent[v]:
                parent[v] = parent[parent[v]]
                v = parent[v]
            return v

        components = n
        for u, v, sign in edges:
            if values.get(u, 0) ^ values.get(v, 0) != sign:
                return False
            a, b = find(u), find(v)
            if a != b:
                parent[a] = b
                components -= 1
        return certificate.components == components

    if not isinstance(certificate, Conflict):
        return False
    cycle = certificate.edge_cycle
    if len(cycle) < 3 or len(set(cycle)) != len(cycle):
        return False
    if any(type(i) is not int or i < 0 or i >= len(edges) for i in cycle):
        return False
    if sum(edges[i][2] for i in cycle) % 2 != 1:
        return False
    u, v, _ = edges[cycle[0]]
    for start, current in ((u, v), (v, u)):
        seen = {start}
        for i in cycle[1:]:
            if current in seen:
                break
            seen.add(current)
            a, b, _ = edges[i]
            if current == a:
                current = b
            elif current == b:
                current = a
            else:
                break
        else:
            if current == start:
                return True
    return False


def two_cnf(edges: tuple[Edge, ...]) -> tuple[tuple[int, int], ...]:
    """Signed 1-based DIMACS literals. Each clause excludes one forbidden pair."""
    clauses = []
    for u, v, sign in edges:
        x, y = u + 1, v + 1
        if sign == 0:
            clauses.extend(((x, -y), (-x, y)))
        else:
            clauses.extend(((x, y), (-x, -y)))
    return tuple(clauses)
