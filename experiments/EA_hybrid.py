"""Finite search for prefix-cut residuals of parity plus matched implication trees."""
from __future__ import annotations

from itertools import product
from random import Random


def tree_from_prufer(word: tuple[int, ...], n: int) -> list[tuple[int, int]]:
    if n == 1:
        return []
    degrees = [1] * n
    for vertex in word:
        degrees[vertex] += 1
    edges = []
    for vertex in word:
        leaf = degrees.index(1)
        edges.append((leaf, vertex))
        degrees[leaf] -= 1
        degrees[vertex] -= 1
    u, v = (i for i, deg in enumerate(degrees) if deg == 1)
    edges.append((u, v))
    return edges


def implication_rows(n: int, word: tuple[int, ...], orientation: int) -> tuple[int, ...]:
    """Row i gives all j such that x_i implies y_j; diagonal edges are present."""
    rows = [1 << i for i in range(n)]
    for k, (u, v) in enumerate(tree_from_prufer(word, n)):
        if orientation & (1 << k):
            u, v = v, u
        rows[u] |= 1 << v
    return tuple(rows)


def unions(rows: tuple[int, ...]) -> list[int]:
    neighborhoods = [0]
    for row in rows:
        neighborhoods.extend([mask | row for mask in neighborhoods])
    return neighborhoods


def hybrid_keys(rows: tuple[int, ...]) -> set[tuple]:
    n = len(rows)
    full = (1 << n) - 1
    keys = set()
    for x, required in enumerate(unions(rows)):
        parity = x.bit_count() & 1
        holes = n - required.bit_count()
        if holes >= 2:
            keys.add(('slice', required, parity))
        elif holes == 1:
            point = required if required.bit_count() % 2 == parity else full
            keys.add(('point', point))
        elif parity == n % 2:
            keys.add(('point', full))
        else:
            keys.add(('empty',))
    return keys


def brute_truth_tables(rows: tuple[int, ...]) -> set[int]:
    """Direct semantics; independent of neighborhood union and rank classification."""
    n = len(rows)
    tables = set()
    for x in range(1 << n):
        table = 0
        for y in range(1 << n):
            same_parity = (x.bit_count() + y.bit_count()) % 2 == 0
            implications_hold = all(not (x >> i & 1) or (y & row == row)
                                    for i, row in enumerate(rows))
            if same_parity and implications_hold:
                table |= 1 << y
        tables.add(table)
    return tables


def count_hybrid(rows: tuple[int, ...]) -> tuple[int, bool]:
    keys = hybrid_keys(rows)
    empty = ('empty',) in keys
    return len(keys) - int(empty), empty


def exhaust_trees(n: int, crosscheck: bool) -> dict:
    histogram: dict[int, int] = {}
    witness: dict[int, tuple] = {}
    for word in product(range(n), repeat=max(0, n-2)):
        for orientation in range(1 << (n - 1)):
            rows = implication_rows(n, word, orientation)
            count, dead = count_hybrid(rows)
            if crosscheck:
                direct = brute_truth_tables(rows)
                if (count, dead) != (len(direct - {0}), 0 in direct):
                    raise AssertionError((rows, count, direct))
            histogram[count] = histogram.get(count, 0) + 1
            witness.setdefault(count, (word, orientation, rows))
    extreme = max(histogram)
    smaller = sorted(value for value in histogram if value < extreme)
    second = smaller[-1] if smaller else None
    word, orientation, rows = witness[extreme]
    return {'pairs': n, 'instances': sum(histogram.values()),
            'histogram_nonzero': dict(sorted(histogram.items())),
            'maximum_nonzero': extreme, 'second_distinct_nonzero': second,
            'first_maximizer': {'prufer': word, 'orientation': orientation, 'rows': rows},
            'truth_table_crosscheck': crosscheck}


def sample_trees(n: int, budget: int, seed: int) -> dict:
    rng = Random(seed)
    histogram: dict[int, int] = {}
    for _ in range(budget):
        word = tuple(rng.randrange(n) for _ in range(n - 2))
        rows = implication_rows(n, word, rng.randrange(1 << (n - 1)))
        count, _ = count_hybrid(rows)
        histogram[count] = histogram.get(count, 0) + 1
    star = (1, *(1 | (1 << i) for i in range(1, n)))
    return {'pairs': n, 'seed': seed, 'draws_with_replacement': budget,
            'minimum_nonzero': min(histogram), 'maximum_nonzero': max(histogram),
            'in_star_nonzero': count_hybrid(star)[0]}


def in_star(n: int) -> tuple[int, ...]:
    return (1, *(1 | (1 << i) for i in range(1, n)))


def subdivided_star(n: int) -> tuple[int, ...]:
    return (1, *(1 | (1 << i) for i in range(1, n-1)), (1 << (n-1)) | 2)


def connected_digraph(n: int, arcs: list[tuple[int, int]]) -> bool:
    reached = {0}
    for _ in range(n):
        for u, v in arcs:
            if u in reached or v in reached:
                reached.update((u, v))
    return len(reached) == n


def exhaust_digraphs(n: int, direct: bool) -> dict:
    arcs = [(i, j) for i in range(n) for j in range(n) if i != j]
    count_connected = 0
    histogram: dict[int, int] = {}
    for mask in range(1 << len(arcs)):
        selected = [arc for i, arc in enumerate(arcs) if mask & (1 << i)]
        if not connected_digraph(n, selected):
            continue
        count_connected += 1
        rows = [1 << i for i in range(n)]
        for u, v in selected:
            rows[u] |= 1 << v
        packed = tuple(rows)
        nonzero, dead = count_hybrid(packed)
        if direct:
            tables = brute_truth_tables(packed)
            if (nonzero, dead) != (len(tables - {0}), 0 in tables):
                raise AssertionError((packed, nonzero, tables))
        histogram[nonzero] = histogram.get(nonzero, 0) + 1
        if n >= 3 and nonzero > 2**n - n:
            raise AssertionError(('SAT-04 upper bound', n, selected))
        if n >= 4:
            only_one_target = len({v for _, v in selected}) == 1
            if (nonzero == 2**n - n) != only_one_target:
                raise AssertionError(('SAT-04 uniqueness', n, selected))
    return {'pairs': n, 'mask_count': 1 << len(arcs), 'weakly_connected': count_connected,
            'histogram_nonzero': dict(sorted(histogram.items())),
            'truth_table_crosscheck': direct}


def tree_signature(n: int, edges: tuple[tuple[int, int], ...]) -> tuple[str, int]:
    """Complete unrooted isomorphism invariant and order of its automorphism group."""
    from collections import Counter
    from math import factorial, prod
    adjacency = [[] for _ in range(n)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)

    def rooted(vertex: int, parent: int) -> tuple[str, int]:
        children = sorted(rooted(k, vertex) for k in adjacency[vertex] if k != parent)
        child_types = Counter(code for code, _ in children)
        stabilizer = prod(order for _, order in children) * prod(factorial(i) for i in child_types.values())
        return '(' + ''.join(code for code, _ in children) + ')', stabilizer

    rooted_codes = [rooted(vertex, -1) for vertex in range(n)]
    smallest = min(code for code, _ in rooted_codes)
    same = [stabilizer for code, stabilizer in rooted_codes if code == smallest]
    return smallest, len(same) * same[0]


def shape_census(max_n: int) -> list[dict]:
    from math import factorial
    shapes = {tree_signature(1, ())[0]: ((), 1)}
    output = []
    for n in range(1, max_n+1):
        if n > 1:
            grown = {}
            for old_edges, _ in shapes.values():
                for attach in range(n-1):
                    edges = (*old_edges, (attach,n-1))
                    key, aut = tree_signature(n, edges)
                    grown.setdefault(key, (edges, aut))
            shapes = grown
        histogram: dict[int,int] = {}
        count_signings = 0
        for edges, aut in shapes.values():
            multiplicity = factorial(n)//aut
            for signing in range(1 << (n-1)):
                rows = [1 << i for i in range(n)]
                for k, (u,v) in enumerate(edges):
                    if signing & (1 << k):
                        u, v = v, u
                    rows[u] |= 1 << v
                nonzero, _ = count_hybrid(tuple(rows))
                histogram[nonzero] = histogram.get(nonzero,0) + multiplicity
                count_signings += 1
        expected_labeled = n**max(0,n-2) * (1 << (n-1))
        if sum(histogram.values()) != expected_labeled:
            raise AssertionError(('incomplete shape census', n))
        sorted_widths = sorted(histogram, reverse=True)
        output.append({'pairs': n, 'underlying_unlabelled_tree_shapes': len(shapes),
                       'shape_orientation_pairs_tested': count_signings,
                       'labelled_orientations_represented': sum(histogram.values()),
                       'maximum_nonzero': sorted_widths[0],
                       'second_distinct_nonzero': sorted_widths[1] if len(sorted_widths)>1 else None,
                       'histogram_label_weighted': dict(sorted(histogram.items()))})
    return output
