"""Run the published finite controls. See algorithms/SAT_frontier.md for costs."""
from __future__ import annotations

import argparse
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'algorithms'))
from SAT_frontier import affine_profile, equality_cnf, equality_profiles, frontier_profile
from EA_hybrid import (brute_truth_tables, count_hybrid, exhaust_digraphs, exhaust_trees,
                       in_star, sample_trees, shape_census, subdivided_star)


def cnf_satisfied(formula, assignment):
    return all(any(bool(assignment >> (abs(lit) - 1) & 1) == (lit > 0)
                   for lit in clause) for clause in formula)


def allowed_clauses(n):
    return [tuple(sign * j for j, sign in enumerate(signs, 1) if sign)
            for signs in product((-1, 0, 1), repeat=n)]


def cnf_control():
    summary = []
    for n in range(4):
        candidates = allowed_clauses(n)
        max_clauses = 3 if n == 3 else len(candidates)
        instances = orders = positive = 0
        for size in range(max_clauses + 1):
            for formula in combinations(candidates, size):
                expected = any(cnf_satisfied(formula, mask) for mask in range(1 << n))
                instances += 1
                positive += int(expected)
                for order in permutations(range(1, n + 1)):
                    result = frontier_profile(n, formula, order)
                    if result['sat'] != expected:
                        raise AssertionError((n, formula, order))
                    orders += 1
        summary.append({'variables': n, 'max_clauses': max_clauses, 'formulas': instances,
                        'order_tests': orders, 'satisfiable': positive})
    special = [(0, (), (), True), (0, ((),), (), False),
               (3, ((-2, 2, 2), (-1, -1), (3, 3)), (3, 2, 1), True),
               (3, ((2,), (2,), (-2,)), (1, 2, 3), False),
               (3, ((1, 3), (2,)), (3, 1, 2), True)]
    for n, formula, order, expected in special:
        if frontier_profile(n, formula, order)['sat'] != expected:
            raise AssertionError(('special', n, formula))
    seed = 4102701
    rng = Random(seed)
    positives = 0
    for _ in range(320):
        n = rng.randrange(3, 9)
        formula = [tuple(v if rng.randrange(2) else -v for v in rng.sample(range(1,n+1),3))
                   for _ in range(rng.randrange(1, 8*n+1))]
        order = rng.sample(range(1, n+1), n)
        expected = any(cnf_satisfied(formula, mask) for mask in range(1 << n))
        if frontier_profile(n, formula, order)['sat'] != expected:
            raise AssertionError(('random', n, formula, order))
        positives += int(expected)
    return {'exhaustive': summary, 'special_cases': len(special),
            'random_3cnf': {'seed': seed, 'draws': 320, 'variables_range': [3,8],
                           'satisfiable': positives}}


def expanded_masks(positions):
    masks = [0]
    for position in positions:
        masks.extend([value | (1 << position) for value in masks])
    return masks


def equality_control():
    records = []
    for m in range(5):
        n = 2*m
        formula = equality_cnf(m)
        truth = [cnf_satisfied(formula, mask) for mask in range(1 << n)]
        for cut_mask in range(1 << n):
            left = [i for i in range(n) if cut_mask & (1 << i)]
            right = [i for i in range(n) if not cut_mask & (1 << i)]
            order = tuple(i+1 for i in left+right)
            left_words = expanded_masks(left)
            right_words = expanded_masks(right)
            residuals = {tuple(truth[lo | hi] for hi in right_words) for lo in left_words}
            empty = (False,) * len(right_words) in residuals
            width, dead = equality_profiles(m, order)
            result = frontier_profile(n, formula, order)
            k = len(left)
            if ((len(residuals), empty) != (width[k], dead[k]) or
                    result['widths'] != width or result['dead_at_cut'] != dead):
                raise AssertionError((m, cut_mask, width, len(residuals)))
        records.append({'pairs': m, 'all_cut_subsets': 1 << n, 'truth_table_rows': 1 << n})
    return records


def affine_control():
    records = []
    for n in range(4):
        for h in range(4):
            tested = feasible = 0
            for matrix in range(1 << (n*h)):
                rows = [(matrix >> (n*i)) & ((1 << n)-1) for i in range(h)]
                columns = [sum(((row >> j) & 1) << k for k, row in enumerate(rows))
                           for j in range(n)]
                for rhs in range(1 << h):
                    truth = [all((row & x).bit_count() % 2 == ((rhs >> i) & 1)
                                 for i, row in enumerate(rows)) for x in range(1 << n)]
                    feasible += int(any(truth))
                    for cut in range(n + 1):
                        tables = {tuple(truth[a | (b << cut)] for b in range(1 << (n-cut)))
                                  for a in range(1 << cut)}
                        dead = (False,)*(1 << (n-cut)) in tables
                        if affine_profile(columns, rhs, cut) != (len(tables)-int(dead),dead):
                            raise AssertionError(('affine', n, h, matrix, rhs, cut))
                        tested += 1
            records.append({'variables': n, 'equations': h, 'feasible_matrix_rhs': feasible,
                            'tested_matrix_rhs_prefix_cuts': tested})
    return records


def check_counterexamples():
    m = 2
    cnf = equality_cnf(m)
    patterns = [[int(cnf_satisfied(cnf, x | (y << m))) for y in range(1 << m)]
                for x in range(1 << m)]
    if patterns[1] == patterns[2] or len({tuple(row) for row in patterns}) != 4:
        raise AssertionError('equality counterexamples')
    two = brute_truth_tables((1, 3))
    three = brute_truth_tables((7, 2, 4))
    if len(two - {0}) != 3 or len(three - {0}) != 5:
        raise AssertionError('hybrid boundary counterexamples')
    corpus = json.loads((ROOT/'counterexamples/SAT_witnesses.json').read_text())
    if (corpus['equality_tables_y_in_mask_order'] != patterns or
            corpus['hybrid_small_nonzero'] != [len(two-{0}),len(three-{0})]):
        raise AssertionError('stored counterexample differs from evaluation')
    return {'verified_controls': corpus['ids']}


def semantic_payload(deep):
    trees = [exhaust_trees(n, n<=4) for n in range(1, (7 if deep else 6) + 1)]
    for row in trees:
        n = row['pairs']
        if n >= 3 and row['maximum_nonzero'] != (1 << n)-n:
            raise AssertionError(('SAT-04', row))
    return {'version': 1, 'mode': 'deep' if deep else 'standard',
            'cnf': cnf_control(), 'equality_cuts': equality_control(),
            'affine_cuts': affine_control(), 'counterexamples': check_counterexamples(),
            'hybrid_labelled_oriented_trees': trees,
            'hybrid_indexed_connected_digraphs': [exhaust_digraphs(n,True) for n in range(1,5)],
            'hybrid_seeded_larger_trees': [sample_trees(n, 96, 7100+n) for n in range(7,12)],
            'explicit_extremal_families': [
                {'pairs': n, 'in_star_nonzero': count_hybrid(in_star(n))[0],
                 'subdivided_in_star_nonzero': count_hybrid(subdivided_star(n))[0]}
                for n in range(4,15)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument('--deep', action='store_true', help='add complete n=7 tree census')
    scope.add_argument('--tree7-only', action='store_true', help='replay the extra n=7 census')
    scope.add_argument('--shapes-only', action='store_true', help='all tree shapes and orientations n<=10')
    parser.add_argument('--check', type=Path, help='byte-compare against saved JSON')
    parser.add_argument('--write', type=Path, help='write exact sorted JSON')
    args = parser.parse_args()
    if args.tree7_only:
        payload = exhaust_trees(7, False)
    elif args.shapes_only:
        payload = shape_census(10)
    else:
        payload = semantic_payload(args.deep)
    encoded = (json.dumps(payload, indent=2, sort_keys=True) + '\n').encode()
    if args.check and args.check.read_bytes() != encoded:
        raise SystemExit(f'reproduction mismatch: {args.check}')
    if args.write:
        args.write.write_bytes(encoded)
    if args.check or args.write:
        print(hashlib.sha256(encoded).hexdigest())
    else:
        sys.stdout.buffer.write(encoded)


if __name__ == '__main__':
    main()
