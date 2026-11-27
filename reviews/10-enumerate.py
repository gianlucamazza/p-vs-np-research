"""Independent finite truth-table audit using only the Python standard library."""

from functools import lru_cache
from itertools import combinations, permutations, product
import json


@lru_cache(maxsize=None)
def subassignments(mask):
    """All subsets of mask in increasing numeric order, including the empty one."""
    subset = mask
    descending = [subset]
    while subset:
        subset = (subset - 1) & mask
        descending.append(subset)
    return tuple(reversed(descending))


def residuals(truth, n, prefix):
    suffixes = subassignments(((1 << n) - 1) ^ prefix)
    return {
        tuple(truth[left | right] for right in suffixes)
        for left in subassignments(prefix)
    }


def summary(rows):
    return sum(any(row) for row in rows), any(not any(row) for row in rows)


def expect(actual, wanted):
    if actual != wanted:
        raise ValueError(f"unexpected result: {actual!r}, expected {wanted!r}")


def check_matching():
    checks = 0
    order_example = {}
    for m in range(6):
        n = 2 * m
        lo = (1 << m) - 1
        truth = [((word & lo) == (word >> m)) for word in range(1 << n)]
        for cut in range(1 << n):
            left, right = cut & lo, cut >> m
            split = (left ^ right).bit_count()
            closed_pair = bool(left & right)
            expect(summary(residuals(truth, n, cut)), (1 << split, closed_pair))
            checks += 1
        if m == 5:
            blocked = list(range(m)) + list(range(m, n))
            interleaved = [j for i in range(m) for j in (i, m + i)]
            for name, order in (("blocked", blocked), ("interleaved", interleaved)):
                cuts = [0]
                for i in order:
                    cuts.append(cuts[-1] | (1 << i))
                order_example[name] = [len(residuals(truth, n, c)) for c in cuts]
    return {"cuts_checked": checks, "pairs": [0, 5], "five_pairs": order_example}


def syndrome(columns, word):
    total = 0
    for i, column in enumerate(columns):
        if (word >> i) & 1:
            total ^= column
    return total


def log2_exact(cardinality):
    if cardinality < 1 or cardinality & (cardinality - 1):
        raise ValueError("image cardinality is not a positive power of two")
    return cardinality.bit_length() - 1


def check_affine():
    counts = {"satisfiable_cuts": 0, "inconsistent_cuts": 0}
    shapes = [(r, n) for r in range(4) for n in range(4)] + [(2, 4)]
    for r, n in shapes:
        full = (1 << n) - 1
        for matrix in product(range(1 << r), repeat=n):
            values = [syndrome(matrix, w) for w in range(1 << n)]
            images = [
                {values[w] for w in subassignments(mask)}
                for mask in range(1 << n)
            ]
            ranks = tuple(log2_exact(len(image)) for image in images)
            for b in range(1 << r):
                truth = [s == b for s in values]
                for cut in range(1 << n):
                    actual = summary(residuals(truth, n, cut))
                    if b in images[full]:
                        d = ranks[cut] + ranks[cut ^ full] - ranks[full]
                        expect(actual, (1 << d, ranks[cut] > d))
                        counts["satisfiable_cuts"] += 1
                    else:
                        expect(actual, (0, True))
                        counts["inconsistent_cuts"] += 1
    return {"row_col_shapes": shapes, **counts}


def check_implications():
    checks = 0
    for l, r in product(range(4), repeat=2):
        for edges in range(1 << (l * r)):
            edge_list = [
                (x, y) for x in range(l) for y in range(r)
                if (edges >> (r * x + y)) & 1
            ]
            truth = [
                all(not ((word >> x) & 1) or ((word >> (l + y)) & 1)
                    for x, y in edge_list)
                for word in range(1 << (l + r))
            ]
            unions = {
                frozenset(y for x, y in edge_list if (prefix >> x) & 1)
                for prefix in range(1 << l)
            }
            expect(summary(residuals(truth, l + r, (1 << l) - 1)), (len(unions), False))
            checks += 1
    return {"bipartite_graphs_checked": checks, "left_and_right_sizes": [0, 3]}


def all_cycles(vertices):
    """Cycles of the complete simple graph, modulo rotation and reversal."""
    cycles = []
    for length in range(3, len(vertices) + 1):
        for chosen in combinations(vertices, length):
            for tail in permutations(chosen[1:]):
                if tail[0] > tail[-1]:
                    continue
                path = (chosen[0],) + tail
                cycle = [
                    tuple(sorted((path[i - 1], path[i]))) for i in range(length)
                ]
                cycles.append(cycle)
    return cycles


def components(n, edges):
    reach = [{v} for v in range(n)]
    for x, y in edges:
        reach[x].add(y)
        reach[y].add(x)
    for v in range(n):
        for s in reach:
            if v in s:
                s.update(reach[v])
    return len({frozenset(s) for s in reach})


def valid_assignments(n, labels):
    return [
        w for w in range(1 << n)
        if all((((w >> x) ^ (w >> y)) & 1) == bit for (x, y), bit in labels.items())
    ]


def check_graphs():
    consistent = inconsistent = 0
    for n in range(5):
        vs = tuple(range(n))
        pairs = list(combinations(vs, 2))
        cycles = all_cycles(vs)
        for code in product((-1, 0, 1), repeat=len(pairs)):
            labels = {pair: v for pair, v in zip(pairs, code) if v != -1}
            solutions = valid_assignments(n, labels)
            bad_cycle = any(
                all(e in labels for e in cycle) and sum(labels[e] for e in cycle) % 2
                for cycle in cycles
            )
            expect(len(solutions), 0 if bad_cycle else 1 << components(n, labels))
            if bad_cycle:
                inconsistent += 1
            else:
                consistent += 1
    return {"vertices": [0, 4], "consistent_graphs": consistent,
            "inconsistent_graphs": inconsistent}


def check_cycle_locality():
    global_checks = deletion_checks = 0
    for n in range(3, 9):
        cycle = [(i, (i + 1) % n) for i in range(n)]
        for word in range(1 << n):
            if word.bit_count() % 2 == 0:
                continue
            labels = {edge: (word >> i) & 1 for i, edge in enumerate(cycle)}
            expect(len(valid_assignments(n, labels)), 0)
            global_checks += 1
            for missing in cycle:
                fewer = {e: bit for e, bit in labels.items() if e != missing}
                expect(len(valid_assignments(n, fewer)), 2)
                deletion_checks += 1
    return {"cycle_lengths": [3, 8], "odd_signings": global_checks,
            "single_edge_deletions": deletion_checks}


def main():
    return {
        "version": 1,
        "matching": check_matching(),
        "affine": check_affine(),
        "implication": check_implications(),
        "signed_simple_graph": check_graphs(),
        "odd_cycle_locality": check_cycle_locality(),
    }


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True, indent=2))
