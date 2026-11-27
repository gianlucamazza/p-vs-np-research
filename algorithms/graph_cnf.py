"""Polynomial many-one encodings of three simple undirected graph decisions."""
from itertools import combinations


def exactly_one(items):
    return [list(items)] + [[-a, -b] for a, b in combinations(items, 2)]


def graph_cnf(n, edges, problem, k=0):
    """The encoded input uses an explicit adjacency matrix; k is unsigned binary."""
    if type(n) is not int or n < 0 or type(k) is not int or k < 0:
        raise ValueError("invalid size")
    edges = set(edges)
    if any(not 0 <= a < b < n for a, b in edges):
        raise ValueError("invalid simple graph")
    if problem == "color":
        if k >= n:
            return 0, []
        def color(vertex, c):
            return 1 + vertex*k + c
        cnf = [cl for v in range(n) for cl in exactly_one([color(v,c) for c in range(k)])]
        cnf.extend([-color(a,c), -color(b,c)] for a,b in sorted(edges) for c in range(k))
        return n*k, cnf
    if problem not in ("clique","hamilton"):
        raise ValueError("unknown problem")
    if (problem == "clique" and k > n) or (problem == "hamilton" and n < 3):
        return 0, [[]]
    slots = k if problem == "clique" else n
    def at(slot, vertex):
        return 1 + slot*n + vertex
    cnf = [cl for s in range(slots) for cl in exactly_one([at(s,v) for v in range(n)])]
    for s, t in combinations(range(slots), 2):
        cnf.extend([-at(s,v), -at(t,v)] for v in range(n))
        if problem == "hamilton" and (t != s+1 and (s,t) != (0,slots-1)):
            continue
        for a, b in combinations(range(n), 2):
            if (a,b) not in edges:
                cnf.extend(([-at(s,a), -at(t,b)], [-at(s,b), -at(t,a)]))
    return slots*n, cnf
