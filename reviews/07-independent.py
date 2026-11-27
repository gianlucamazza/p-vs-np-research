"""Independent finite semantic oracles for the first review. Uses no author module."""
import argparse
import json
from itertools import combinations, permutations, product
from pathlib import Path


def require(condition, case):
    if not condition:
        raise AssertionError(case)


def matching_cuts():
    cases = 0
    for m in range(4):
        n = 2 * m
        for order in permutations(range(n)):
            good_inputs = []
            for word in range(1 << n):
                values = {v: word >> i & 1 for i, v in enumerate(order)}
                if all(values[2*i] == values[2*i+1] for i in range(m)):
                    good_inputs.append(word)
            for k in range(n + 1):
                prefix_mask = (1 << k) - 1
                rows = [0] * (1 << k)
                for word in good_inputs:
                    rows[word & prefix_mask] |= 1 << (word >> k)
                seen = set(order[:k])
                read_counts = [int(2*i in seen) + int(2*i+1 in seen) for i in range(m)]
                live = 1 << read_counts.count(1)
                require(len(set(rows) - {0}) == live, (order, k))
                require((0 in rows) == (2 in read_counts), (order, k))
                cases += 1
    return {"cuts": cases, "maximum_pairs": 3}


def linear_cuts():
    cases = 0
    for height in range(3):
        for width in range(4):
            for columns in product(range(1 << height), repeat=width):
                outputs = [0]
                for column in columns:
                    outputs += [v ^ column for v in outputs]
                for b in range(1 << height):
                    solutions = [i for i, v in enumerate(outputs) if v == b]
                    for k in range(width + 1):
                        rows = [0] * (1 << k)
                        for word in solutions:
                            rows[word % (1 << k)] |= 1 << (word >> k)
                        left = set(outputs[:1 << k])
                        right = set(outputs[::1 << k])
                        active = len(left) * len(right) // len(set(outputs)) if solutions else 0
                        dead = not solutions or len(left) > active
                        require((len(set(rows) - {0}), 0 in rows) == (active, dead),
                                (columns, b, k))
                        cases += 1
    return {"cuts": cases, "maximum_matrix_shape": [2, 3]}


def signed_cycles():
    proper_tests = 0
    signatures = 0
    for n in range(3, 8):
        mask = (1 << n) - 1
        feasible = {word ^ (((word >> 1) | ((word & 1) << (n - 1))) & mask)
                    for word in range(1 << n)}
        for subset in range(mask):
            achievable = {signing & subset for signing in feasible}
            for b in range(1 << n):
                require((b & subset) in achievable, (n, b, subset))
                proper_tests += 1
        for b in range(1 << n):
            require((b in feasible) == (b.bit_count() % 2 == 0), (n, b))
            signatures += 1
    return {"full_cycle_signings": signatures, "proper_subset_checks": proper_tests,
            "maximum_vertices": 7}


def resolution_catalogue():
    # An edge of the square is the false set of a unit clause. A singleton
    # is the false set of a binary clause. A formula is UNSAT iff these cover.
    false_sets = [frozenset(i for i in range(4) if i >> bit & 1 == value)
                  for bit in range(2) for value in range(2)]
    false_sets += [frozenset({i}) for i in range(4)]
    universe = set(range(4))
    counts = {"satisfiable": 0, "unsatisfiable": 0, "minimal_unsatisfiable": 0,
              "unit_free_unsatisfiable": 0}
    for mask in range(1 << 8):
        selected = [s for i, s in enumerate(false_sets) if mask >> i & 1]
        if set().union(*selected) != universe:
            counts["satisfiable"] += 1
            continue
        counts["unsatisfiable"] += 1
        if all(set().union(*(t for t in selected if t != s)) != universe for s in selected):
            counts["minimal_unsatisfiable"] += 1
        if all(len(s) == 1 for s in selected):
            counts["unit_free_unsatisfiable"] += 1
    return counts


def connected(n, edges):
    neighbors = [set() for _ in range(n)]
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
    stack = [0]
    reached = set()
    while stack:
        v = stack.pop()
        if v not in reached:
            reached.add(v)
            stack.extend(neighbors[v] - reached)
    return len(reached) == n


def analyze_two_tree(n, edges):
    edges = tuple(sorted(edges))
    indices = {edge: i for i, edge in enumerate(edges)}
    triangles = []
    for a, b, c in combinations(range(n), 3):
        triple = ((a, b), (a, c), (b, c))
        if all(edge in indices for edge in triple):
            triangles.append(sum(1 << indices[edge] for edge in triple))
    require(len(triangles) == n - 2, (n, edges))
    all_covered = (1 << len(triangles)) - 1
    coverage = set()
    num_trees = 0
    for tree in combinations(edges, n - 1):
        if connected(n, tree):
            mask = sum(1 << indices[edge] for edge in tree)
            coverage.add(sum(1 << i for i, tri in enumerate(triangles)
                             if (tri & mask).bit_count() == 2))
            num_trees += 1
    size = 1 if all_covered in coverage else 2
    require(any((a | b) == all_covered for a in coverage for b in coverage),
            ("no portfolio", n, edges))
    feasible = {sum(((((assignment >> u) ^ (assignment >> v)) & 1) << i)
                    for i, (u, v) in enumerate(edges)) for assignment in range(1 << n)}
    for signing in range(1 << len(edges)):
        a_triangle_fails = any((tri & signing).bit_count() % 2 for tri in triangles)
        require(a_triangle_fails == (signing not in feasible), (n, edges, signing))
    return size, num_trees


def two_trees():
    graphs = [{(0, 1), (0, 2), (1, 2)}]
    results = []
    count_signings = 0
    for n in range(3, 7):
        need_two = 0
        for edges in graphs:
            size, _ = analyze_two_tree(n, edges)
            need_two += (size == 2)
            count_signings += 1 << len(edges)
        results.append({"vertices": n, "construction_order_graphs": len(graphs),
                        "require_two_trees": need_two})
        if n < 6:
            graphs = [edges | {(u, n), (v, n)} for edges in graphs for u, v in sorted(edges)]
    three_sun = {(0, 1), (0, 2), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4),
                 (0, 5), (2, 5)}
    size, trees = analyze_two_tree(6, three_sun)
    require(size == 2, "three-sun")
    return {"ranges": results, "all_signings_in_range": count_signings,
            "three_sun_spanning_trees": trees, "three_sun_portfolio_minimum": size}


def hybrid_digraphs():
    results = []
    for n in (3, 4):
        arcs = tuple((u, v) for u in range(n) for v in range(n) if u != v)
        allowed = []
        for x in range(1 << n):
            one_prefix = []
            for y in range(1 << n):
                if x & ~y or (x.bit_count() - y.bit_count()) % 2:
                    continue
                forbidden = sum(1 << i for i, (u, v) in enumerate(arcs)
                                if x >> u & 1 and not y >> v & 1)
                one_prefix.append((1 << y, forbidden))
            allowed.append(one_prefix)
        by_width = {}
        inward_stars = {sum(1 << i for i, (_, v) in enumerate(arcs) if v == c)
                        for c in range(n)}
        for digraph in range(1 << len(arcs)):
            if not connected(n, [edge for i, edge in enumerate(arcs) if digraph >> i & 1]):
                continue
            live_tables = set()
            for candidates in allowed:
                table = sum(term for term, forbidden in candidates if not digraph & forbidden)
                if table:
                    live_tables.add(table)
            by_width.setdefault(len(live_tables), set()).add(digraph)
        maximum = max(by_width)
        require(maximum == (1 << n) - n, n)
        require(inward_stars <= by_width[maximum], n)
        if n >= 4:
            require(by_width[maximum] == inward_stars, n)
        results.append({"vertices": n, "connected_loopless_digraphs": sum(map(len, by_width.values())),
                        "maximum_live_width": maximum, "maximizers": len(by_width[maximum]),
                        "inward_stars": len(inward_stars)})
    return results


def run():
    return {"reviewer": "07", "format_version": 1,
            "matching": matching_cuts(), "affine": linear_cuts(),
            "cycles": signed_cycles(), "catalogue": resolution_catalogue(),
            "two_tree": two_trees(), "implication_parity": hybrid_digraphs()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="compare committed evidence")
    args = parser.parse_args()
    results = run()
    if args.check:
        expected = json.loads(Path(__file__).with_name("07-independent.json").read_text())
        require(results == expected, (results, expected))
    print(json.dumps(results, indent=2, sort_keys=True))
