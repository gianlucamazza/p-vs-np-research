"""Certificates that short fundamental cycles span the binary cycle space."""

from itertools import combinations

Pair = tuple[int, int]


def k_tree(k: int, parents: tuple[tuple[int, ...], ...]) -> tuple[int, tuple[Pair, ...]]:
    """Start at K_(k+1). Each new vertex specifies its existing parent clique."""
    n = k + 1
    edges = set(combinations(range(n), 2))
    for clique in parents:
        if len(clique) != k or tuple(sorted(set(clique))) != clique or clique[0] < 0 or clique[-1] >= n:
            raise ValueError("expected k increasing distinct earlier vertices")
        if any(pair not in edges for pair in combinations(clique, 2)):
            raise ValueError("parents must form a clique")
        edges.update((v, n) for v in clique)
        n += 1
    return n, tuple(sorted(edges))


def spanning_tree(n: int, edges: tuple[Pair, ...], mask: int) -> bool:
    if n < 1 or mask < 0 or mask >> len(edges) or mask.bit_count() != n - 1:
        return False
    parent = list(range(n))

    def root(v: int) -> int:
        while v != parent[v]:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    for i, (u, v) in enumerate(edges):
        if mask & (1 << i):
            a, b = root(u), root(v)
            if a == b:
                return False
            parent[a] = b
    return True


def tree_masks(n: int, edges: tuple[Pair, ...]):
    if n < 1:
        return
    for indices in combinations(range(len(edges)), n - 1):
        mask = sum(1 << i for i in indices)
        if spanning_tree(n, edges, mask):
            yield mask


def triangle_vectors(n: int, edges: tuple[Pair, ...]) -> tuple[int, ...]:
    ids = {edge: i for i, edge in enumerate(edges)}
    triangles = []
    for vertices in combinations(range(n), 3):
        pairs = tuple(combinations(vertices, 2))
        if all(pair in ids for pair in pairs):
            triangles.append(sum(1 << ids[pair] for pair in pairs))
    return tuple(triangles)


def binary_rank(vectors) -> int:
    pivots = {}
    for row in vectors:
        while row:
            lead = row.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = row
                break
            row ^= pivots[lead]
    return len(pivots)


def _fundamental_triangles(tree: int, triangles: tuple[int, ...]) -> int:
    return sum(1 << j for j, cycle in enumerate(triangles) if (tree & cycle).bit_count() == 2)


def portfolio_rank(trees: tuple[int, ...], triangles: tuple[int, ...]) -> int:
    rows = [cy for cy in triangles if any((cy & tree).bit_count() == 2 for tree in trees)]
    return binary_rank(rows)


def verify_portfolio(n: int, edges: tuple[Pair, ...], trees: tuple[int, ...]) -> bool:
    if not trees or any(not spanning_tree(n, edges, tree) for tree in trees):
        return False
    return portfolio_rank(trees, triangle_vectors(n, edges)) == len(edges) - n + 1


def construct_two_trees(parents: tuple[Pair, ...]) -> tuple[int, tuple[Pair, ...], tuple[int, int]]:
    n, edges = k_tree(2, parents)
    first = {(0, 1), (0, 2)}
    second = {(0, 1), (1, 2)}
    for v, (a, b) in enumerate(parents, 3):
        first.add((a, v))
        second.add((b, v))
    masks = tuple(sum(1 << i for i, e in enumerate(edges) if e in tree) for tree in (first, second))
    return n, edges, masks


def one_tree_possible(n: int, edges: tuple[Pair, ...], triangles: tuple[int, ...]) -> bool:
    target = len(edges) - n + 1
    # The fundamental cycles of each individual tree are independent.
    return any(_fundamental_triangles(tree, triangles).bit_count() == target for tree in tree_masks(n, edges))


def find_two_trees(n: int, edges: tuple[Pair, ...]) -> tuple[int, ...] | None:
    """Exact existence search. Return immediately on a positive certificate."""
    triangles = triangle_vectors(n, edges)
    target = len(edges) - n + 1
    if binary_rank(triangles) != target:
        return None
    covers = {}
    for tree in tree_masks(n, edges):
        covered = _fundamental_triangles(tree, triangles)
        if covered.bit_count() == target:
            return (tree,)
        if any(covered | old == old for old in covers):
            continue
        for old, previous_tree in covers.items():
            union = old | covered
            if union.bit_count() < target:
                continue
            if binary_rank(cy for i, cy in enumerate(triangles) if union & (1 << i)) == target:
                return previous_tree, tree
        # A subset can be replaced in every future candidate pair by its superset.
        covers = {c: t for c, t in covers.items() if c | covered != covered}
        covers[covered] = tree
    return None


def histories(k: int, final_n: int):
    """All histories in arrival order with roots labelled 0..k (no isomorphism quotient)."""
    if final_n < k + 1:
        raise ValueError("too few vertices")

    def extend(record, cliques, n):
        if n == final_n:
            yield record
            return
        for clique in cliques:
            children = tuple(tuple(v for v in clique if v != omit) + (n,) for omit in clique)
            yield from extend(record + (clique,), cliques + children, n + 1)

    base = tuple(combinations(range(k + 1), k))
    yield from extend((), base, k + 1)
