"""Reproduce signed-graph tests and bounded spanning-tree portfolio searches."""

import argparse
from collections import Counter
from dataclasses import asdict
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import platform
import random
import statistics
import sys
import time
import tracemalloc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algorithms" / "PC-parity"))
from parity import Conflict, Potential, encoded_bits, solve, two_cnf, validate
from portfolio import (
    binary_rank, construct_two_trees, find_two_trees, histories, k_tree, one_tree_possible,
    portfolio_rank, tree_masks, triangle_vectors, verify_portfolio,
)


def require(test, detail):
    if not test:
        raise RuntimeError(str(detail))


def pretty(obj):
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


@cache
def xor_truth(n, u, v, parity):
    return sum(1 << x for x in range(1 << n) if (((x >> u) ^ (x >> v)) & 1) == parity)


def truth(n, edges):
    remaining = (1 << (1 << n)) - 1
    for u, v, parity in edges:
        remaining &= xor_truth(n, u, v, parity)
    return remaining


@cache
def clause_truth(n, clause):
    mask = 0
    for x in range(1 << n):
        if any(bool(x & (1 << (abs(lit) - 1))) == (lit > 0) for lit in clause):
            mask |= 1 << x
    return mask


def cycle(labels):
    return tuple((i, (i + 1) % len(labels), bit) for i, bit in enumerate(labels))


def compare(n, edges):
    cert, stats = solve(n, edges)
    require(validate(n, edges, cert), ("invalid-certificate", n, edges, cert))
    count = truth(n, edges).bit_count()
    if count == 0:
        require(isinstance(cert, Conflict), ("false-positive", n, edges))
    else:
        require(isinstance(cert, Potential) and 1 << cert.components == count, ("wrong-count", n, edges))
    require(stats.adjacency_entries_read <= 2 * len(edges), ("excess-scans", n, edges))
    return count


def exhaustive_graphs():
    rows = []
    for n in range(6):
        pairs = tuple(combinations(range(n), 2))
        sat = unsat = 0
        for states in product(range(3), repeat=len(pairs)):
            edges = tuple((u, v, state - 1) for (u, v), state in zip(pairs, states) if state)
            if compare(n, edges):
                sat += 1
            else:
                unsat += 1
        rows.append({"vertices": n, "sat": sat, "unsat": unsat})
    return rows


def minimal_cycles():
    rows = []
    witnesses = []
    for n in range(3, 9):
        odd = clauses_removed = constraints_removed = 0
        for labels in product((0, 1), repeat=n):
            edges = cycle(labels)
            model_count = compare(n, edges)
            require(model_count == (2 if sum(labels) % 2 == 0 else 0), labels)
            if model_count:
                continue
            odd += 1
            for i in range(n):
                require(truth(n, edges[:i] + edges[i + 1:]).bit_count() == 2, ("edge-minimal", n, labels, i))
                constraints_removed += 1
            clauses = two_cnf(edges)
            truth_rows = [clause_truth(n, c) for c in clauses]
            all_x = (1 << (1 << n)) - 1
            direct = all_x
            for row in truth_rows:
                direct &= row
            require(direct == 0, ("CNF encoding", n, labels))
            for i in range(len(clauses)):
                remaining = all_x
                for j, row in enumerate(truth_rows):
                    if j != i:
                        remaining &= row
                require(remaining.bit_count() == 1, ("clause-minimal", n, labels, i))
                clauses_removed += 1
        rows.append({"vertices": n, "all_labelings": 1 << n, "unsat": odd,
                     "single_constraint_deletions": constraints_removed, "single_clause_deletions": clauses_removed})
    for k in range(8):
        n = max(3, k + 1)
        edges = cycle([0] * (n - 1) + [1])
        tested = 0
        for size in range(k + 1):
            for subset in combinations(edges, size):
                require(truth(n, subset) != 0, ("local-witness", k, edges, subset))
                tested += 1
        require(truth(n, edges) == 0, ("global-witness", k))
        witnesses.append({"k": k, "n": n, "signs_in_cycle_order": [edge[2] for edge in edges],
                          "satisfiable_subsets_checked": tested})
    return rows, witnesses


def validation_edge_cases():
    checked = 0
    for n, edges in ((-1, ()), (1, ((0, 0, 0),)), (2, ((0, 2, 0),)), (2, ((0, 1, 2),)),
                     (2, ((0, 1, 0), (1, 0, 1)))):
        try:
            solve(n, edges)
        except ValueError:
            checked += 1
        else:
            raise RuntimeError(("accepted-invalid-input", n, edges))
    huge_n = (1 << 257) + 3
    huge = ((0, huge_n - 1, 1),)
    cert, stats = solve(huge_n, huge)
    require(isinstance(cert, Potential) and cert.components == huge_n - 1 and validate(huge_n, huge, cert),
            "compact isolated-vertex representation")
    unsigned = cycle([0, 0, 0, 0])
    signed = cycle([0, 0, 0, 1])
    forged = [
        (unsigned, Conflict((0, 1, 2, 3))), (signed, Conflict((0, 2, 1, 3))),
        (signed, Conflict((0, 1, 1, 3))), (signed, Conflict((-1, 1, 2, 3))),
        (signed, Potential((), 1)), (unsigned, Potential((), 2)),
    ]
    for edges, forged_cert in forged:
        require(not validate(4, edges, forged_cert), ("accepted-forgery", forged_cert))
    return {"bad_inputs_rejected": checked, "forged_certificates_rejected": len(forged),
            "compact_isolates": {"n_bits": huge_n.bit_length(), "m": 1, "encoded_bits": encoded_bits(huge_n, huge),
                                 "active_vertices": stats.active_vertices, "count_exponent_bits": cert.components.bit_length()}}


def random_graphs():
    seed = 421857
    rng = random.Random(seed)
    rows = []
    for n in (8, 10, 12):
        outcomes = Counter()
        pairs = tuple(combinations(range(n), 2))
        for t in range(40):
            random_potential = rng.randrange(1 << n)
            es = []
            for u, v in pairs:
                if rng.randrange(4) == 0:
                    bit = (((random_potential >> u) ^ (random_potential >> v)) & 1
                           if t % 2 == 0 else rng.randrange(2))
                    es.append((u, v, bit))
            rng.shuffle(es)
            outcomes["sat" if compare(n, tuple(es)) else "unsat"] += 1
        rows.append({"vertices": n, **outcomes})
    return {"seed": seed, "cases": rows}


@cache
def syndrome_coordinate_masks(dimension):
    return tuple(sum(1 << x for x in range(1 << dimension) if x & (1 << j)) for j in range(dimension))


def detects_all_signings(n, edges, trees):
    """Enumerate all normalized signings; derive observed triangles from tree wedges."""
    first = trees[0]
    non_tree = [i for i in range(len(edges)) if not first & (1 << i)]
    signs = dict(zip(non_tree, syndrome_coordinate_masks(len(non_tree))))
    pair_to_edge = {pair: i for i, pair in enumerate(edges)}
    seen = 0
    for tree in trees:
        neighborhood = [[] for _ in range(n)]
        for i, (u, v) in enumerate(edges):
            if tree & (1 << i):
                neighborhood[u].append((v, i))
                neighborhood[v].append((u, i))
        for incident in neighborhood:
            for ((a, e1), (b, e2)) in combinations(incident, 2):
                e3 = pair_to_edge.get((min(a, b), max(a, b)))
                if e3 is not None:
                    seen |= signs.get(e1, 0) ^ signs.get(e2, 0) ^ signs.get(e3, 0)
    # Mask bit 0 represents the all-zero syndrome.
    return seen == (1 << (1 << len(non_tree))) - 2


def one_tree_counterexample():
    n, edges, repair = construct_two_trees(((0, 1), (1, 2), (0, 2)))
    triangles = triangle_vectors(n, edges)
    trees = tuple(tree_masks(n, edges))
    dims = Counter()
    explicit = None
    for tree in trees:
        rank = portfolio_rank((tree,), triangles)
        dims[rank] += 1
        # Sign only an edge whose fundamental cycle is not a triangle.
        edge_id = next(i for i in range(len(edges)) if not tree & (1 << i)
                       and not any(c & (1 << i) and (tree & c).bit_count() == 2 for c in triangles))
        odd_triangles = [cycle for cycle in triangles if cycle & (1 << edge_id)]
        signed = tuple((u, v, int(i == edge_id)) for i, (u, v) in enumerate(edges))
        require(odd_triangles and truth(n, signed) == 0, ("missing-conflict", tree, edge_id))
        require(not detects_all_signings(n, edges, (tree,)), ("unexpected one-tree certificate", tree))
        if explicit is None:
            explicit = {"spanning_tree_edge_ids": [i for i in range(len(edges)) if tree & (1 << i)],
                        "unique_negative_edge_id": edge_id,
                        "shorter_negative_triangle_edge_ids": [i for i in range(len(edges)) if odd_triangles[0] & (1 << i)]}
    require(verify_portfolio(n, edges, repair) and detects_all_signings(n, edges, repair), "two-tree repair")
    smaller = []
    for size in range(1, 6):
        full = tuple(combinations(range(size), 2))
        eligible = 0
        for mask in range(1 << len(full)):
            graph = tuple(e for i, e in enumerate(full) if mask & (1 << i))
            dim = len(graph) - size + 1
            if dim < 1 or next(tree_masks(size, graph), None) is None:
                continue
            tiny_triangles = triangle_vectors(size, graph)
            if binary_rank(tiny_triangles) == dim:
                eligible += 1
                require(one_tree_possible(size, graph, tiny_triangles), ("smaller obstruction", size, graph))
        smaller.append({"vertices": size, "all_labelled_graphs": 1 << len(full), "eligible_with_positive_cycle_rank": eligible})
    return {"vertices": n, "edges_in_id_order": edges, "cycle_rank": len(edges) - n + 1,
            "all_spanning_trees": len(trees), "one_tree_triangle_rank_histogram": dict(dims), "example": explicit,
            "two_tree_witness_masks": repair, "smaller_connected_triangle_generated_search": smaller}


def constructions():
    records = {}
    for k, first_n, last_n in ((2, 3, 8), (3, 4, 8)):
        rowset = []
        for n in range(first_n, last_n + 1):
            choices = Counter()
            digest = sha256()
            for record in histories(k, n):
                if k == 2:
                    _, graph, witness = construct_two_trees(record)
                else:
                    _, graph = k_tree(k, record)
                    witness = find_two_trees(n, graph)
                if witness is None:
                    raise RuntimeError(("counterexample to portfolio", k, record, graph))
                require(verify_portfolio(n, graph, witness) and detects_all_signings(n, graph, witness),
                        ("invalid tree portfolio", k, record, witness))
                choices[len(witness)] += 1
                digest.update((json.dumps([record, witness], separators=(",", ":")) + "\n").encode())
            rowset.append({"vertices": n, "histories": sum(choices.values()), "certificates_by_returned_tree_count": dict(choices),
                           "sha256_history_witness_stream": digest.hexdigest()})
        records[str(k) + "-tree"] = rowset
    return records


@cache
def color_profile(a, order):
    """Build an eight-vertex 3-tree with the specified three fresh older parents."""
    active = list(range(4))
    record = []
    colors = list(range(4))
    for color in (*order, a):
        record.append(tuple(sorted(active[c] for c in range(4) if c != color)))
        active[color] = len(colors)
        colors.append(color)
    n, graph = k_tree(3, tuple(record))
    return n, graph, tuple(record), tuple(colors)


@cache
def stationary_tree(rule, a, order):
    n, graph, record, colors = color_profile(a, order)
    chosen = {(0, 1), (0, 2), (0, 3)}
    for v, clique in enumerate(record, 4):
        u = next(u for u in clique if colors[u] == rule[colors[v]])
        chosen.add((u, v))
    return sum(1 << i for i, edge in enumerate(graph) if edge in chosen)


def stationary_counterexamples():
    colors = range(4)
    rules = tuple(product(*[tuple(c for c in colors if c != a) for a in colors]))
    profiles = tuple((a, p) for a in colors for p in permutations([c for c in colors if c != a]))
    histogram = Counter()
    digest = sha256()
    best = -1
    explicit = None
    for i, f in enumerate(rules):
        for g in rules[i:]:
            first_failure = None
            passed = 0
            for a, order in profiles:
                exposed = {(u, w) for u, w in combinations(order, 2)
                           if any(policy[w] == u and policy[a] in (u, w) for policy in (f, g))}
                if len(exposed) >= 2:
                    passed += 1
                elif first_failure is None:
                    first_failure = a, order
            require(first_failure is not None, ("successful two-policy pair", f, g))
            a, order = first_failure
            n, graph, record, vertex_colors = color_profile(a, order)
            trees = tuple(stationary_tree(policy, a, order) for policy in (f, g))
            triangles = triangle_vectors(n, graph)
            observed = tuple(t for t in triangles if any((t & tr).bit_count() == 2 for tr in trees))
            rank = binary_rank(observed)
            require(rank < len(graph) - n + 1, ("false-negative profile", f, g, first_failure))
            # A signing supported on the last three edges detects a missed triangle.
            last = tuple(i for i, (u, v) in enumerate(graph) if v == n - 1)
            witness_sign = None
            for k in range(1, 7):
                sign = sum(1 << e for bit, e in enumerate(last) if k & (1 << bit))
                if all((t & sign).bit_count() % 2 == 0 for t in observed):
                    if any((t & sign).bit_count() % 2 for t in triangles):
                        witness_sign = sign
                        break
            require(witness_sign is not None, ("missing adversarial signing", f, g, first_failure))
            entry = [f, g, a, order, witness_sign]
            digest.update((json.dumps(entry, separators=(",", ":")) + "\n").encode())
            histogram[passed] += 1
            if passed > best:
                best = passed
                explicit = {"rules": [f, g], "profiles_passed": passed, "final_color": a,
                            "parent_colors_oldest_first": order, "parents_by_insertion": record,
                            "vertex_colors": vertex_colors, "edges_in_id_order": graph, "tree_masks": trees,
                            "negative_edge_ids": [e for e in range(len(graph)) if witness_sign & (1 << e)],
                            "all_fundamental_triangle_rank": rank, "cycle_rank": len(graph) - n + 1}
    return {"rule_count": len(rules), "unordered_pairs_with_repetition": sum(histogram.values()),
            "profiles_per_pair": len(profiles), "histogram_of_profile_pass_counts": dict(histogram),
            "max_profiles_passed": best, "first_maximizer_with_failure": explicit,
            "sha256_first_failure_and_signing_per_pair": digest.hexdigest()}


def insertion_order_obstruction():
    pairs = tuple(combinations(range(3), 2))
    viable = {masks for masks in product(range(4), repeat=3)
              if all(not all(mask & color for mask in masks) for color in (1, 2))}
    sizes = [len(viable)]
    hashes = [sha256(pretty(sorted(viable)).encode()).hexdigest()]
    for depth in range(1, 5):
        next_states = set()
        for masks in viable:
            for red, blue in product(range(3), repeat=2):
                incident = tuple(int(v == red) + 2 * int(v == blue) for v in range(3))
                exposed = sum(1 for mask, pair in zip(masks, pairs)
                              if (mask & 1 and red in pair) or (mask & 2 and blue in pair))
                children = [(mask, incident[u], incident[v]) for mask, (u, v) in zip(masks, pairs)]
                if exposed >= 2 and all(child in viable for child in children):
                    next_states.add(masks)
                    break
        viable = next_states
        sizes.append(len(viable))
        hashes.append(sha256(pretty(sorted(viable)).encode()).hexdigest())
    require(not viable, ("an increasing tree pair survived", viable))
    level = [(0, 1, 2)]
    record = []
    for _ in range(4):
        children = []
        for clique in level:
            v = 4 + len(record)
            record.append(clique)
            children.extend((i, j, v) for i, j in combinations(clique, 2))
        level = children
    n, graph = k_tree(3, tuple(record))
    return {"root_clique": [0, 1, 2], "base": "K4", "full_ternary_depth": 4,
            "states_by_depth": sizes, "sha256_state_tables_by_depth": hashes,
            "parents_by_insertion": record, "vertices": n, "edges": len(graph), "cycle_rank": len(graph) - n + 1}


def experiment():
    signed_cycles, local_witnesses = minimal_cycles()
    return {
        "benchmarks/PC-results.json": {"protocol": "PC-v1", "all_simple_signed_graphs": exhaustive_graphs(),
            "cycles": signed_cycles, "validation": validation_edge_cases(), "random": random_graphs(),
            "construction_order_graphs": constructions()},
        "counterexamples/PC-witnesses.json": {"protocol": "PC-v1", "bounded_local_rule": local_witnesses,
            "triangle_portfolio_single_tree": one_tree_counterexample(), "two_stationary_color_rules": stationary_counterexamples(),
            "two_increasing_trees": insertion_order_obstruction()},
    }


def profile():
    rows = []
    for n in (32, 128, 512, 2048):
        for label in (0, 1):
            edges = cycle([0] * (n - 1) + [label])
            solve(n, edges)
            times = []
            for _ in range(7):
                start = time.perf_counter_ns()
                cert, work = solve(n, edges)
                times.append(time.perf_counter_ns() - start)
            tracemalloc.start()
            measured_cert, _ = solve(n, edges)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            require(cert == measured_cert and validate(n, edges, cert), "profile certificate")
            rows.append({"vertices": n, "edges": len(edges), "encoded_bits": encoded_bits(n, edges),
                         "sign_xor": label, "median_wall_ns": statistics.median(times),
                         "peak_python_bytes_excluding_prebuilt_input": peak, "core_operations": asdict(work)})
    return {"protocol": "PC-v1", "python": platform.python_version(), "platform": [platform.system(), platform.machine()],
            "clock": "perf_counter_ns; seven samples after one warm-up, tracing disabled; no I/O",
            "memory": "tracemalloc separately; includes returned result, excludes preallocated input and non-Python allocations",
            "benchmarks": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group(required=True)
    opts.add_argument("--check", action="store_true", help="recompute and compare canonical finite evidence byte-for-byte")
    opts.add_argument("--write", action="store_true", help="write the two deterministic evidence files")
    opts.add_argument("--profile", action="store_true", help="print noncanonical host-specific resource measurements")
    args = parser.parse_args()
    if args.profile:
        print(pretty(profile()), end="")
        return
    for relative_path, obj in experiment().items():
        path = ROOT / relative_path
        encoded = pretty(obj)
        if args.write:
            path.write_text(encoded, encoding="utf-8")
        else:
            require(path.read_text(encoding="utf-8") == encoded, ("result mismatch", relative_path))
        print(relative_path, sha256(encoded.encode()).hexdigest())


if __name__ == "__main__":
    main()
