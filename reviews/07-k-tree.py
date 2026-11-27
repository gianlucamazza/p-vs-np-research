"""Exhaust construction-labelled k-trees; verify the fixed color construction."""
import argparse
import json
from itertools import combinations
from pathlib import Path


def test_graph(k, parents):
    n = k + 1 + len(parents)
    colors = list(range(k + 1))
    ordered_edges = set(combinations(range(k + 1), 2))
    trees = [{e for e in ordered_edges if c in e} for c in range(1, k + 1)]
    for vertex, parent_clique in enumerate(parents, k + 1):
        by_color = {colors[v]: v for v in parent_clique}
        available = set(range(k + 1)) - set(by_color)
        if len(available) != 1:
            raise ValueError("invalid parent coloring")
        new_color = available.pop()
        colors.append(new_color)
        ordered_edges.update((v, vertex) for v in parent_clique)
        for c, tree in enumerate(trees, 1):
            parent = by_color[c if c != new_color else 0]
            tree.add((parent, vertex))
    # Direct edge-set reconstruction, using no rank criterion for triangle coverage.
    for tree in trees:
        if len(tree) != n - 1 or not tree <= ordered_edges:
            raise AssertionError((k, parents, tree))
        walk = {0}
        while True:
            new = walk | {v for e in tree if any(u in walk for u in e) for v in e}
            if new == walk:
                break
            walk = new
        if len(walk) != n:
            raise AssertionError(("disconnected", k, parents))
    number = 0
    for triple in combinations(range(n), 3):
        triangle = set(combinations(triple, 2))
        if triangle <= ordered_edges:
            number += 1
            if not any(len(tree & triangle) == 2 for tree in trees):
                raise AssertionError(("uncovered triangle", k, parents, triple))
    return number


def histories(k, n):
    def grow(v, edges, record):
        if v == n:
            yield record
            return
        for vertices in combinations(range(v), k):
            if all(edge in edges for edge in combinations(vertices, 2)):
                yield from grow(v + 1, edges | {(u, v) for u in vertices},
                                record + (vertices,))

    yield from grow(k + 1, set(combinations(range(k + 1), 2)), ())


def run():
    rows = []
    for k, max_n in ((2, 7), (3, 7), (4, 8), (5, 8)):
        for n in range(k + 1, max_n + 1):
            graphs = triangles = 0
            for parents in histories(k, n):
                triangles += test_graph(k, parents)
                graphs += 1
            rows.append({"k": k, "vertices": n, "construction_order_graphs": graphs,
                         "checked_triangles": triangles})
    return {"author": "07", "claim": "PC-PORTK", "ranges": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = run()
    if args.check and result != json.loads(Path(__file__).with_name("07-k-tree.json").read_text()):
        raise ValueError("finite evidence changed")
    print(json.dumps(result, sort_keys=True, indent=2))
