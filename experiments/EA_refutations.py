"""Replay failed monotonicity and raw-collision arguments, and the SAT-07 motif bound."""
from __future__ import annotations

import argparse
from itertools import product
import hashlib
import json
from pathlib import Path

from EA_hybrid import (brute_truth_tables, connected_digraph, count_hybrid, implication_rows,
                       unions)

ROOT = Path(__file__).resolve().parents[1]


def motif(rows):
    n = len(rows)
    extra = [row ^ (1 << i) for i, row in enumerate(rows)]
    sinks = sum(1 << i for i, arcs in enumerate(extra) if arcs == 0)
    return any((outgoing & sinks).bit_count() >= 2 and
               any(entering & (1 << i) for entering in extra)
               for i, outgoing in enumerate(extra))


def direct_count(rows):
    return len(brute_truth_tables(rows) - {0})


def digraph_controls(n):
    arcs = [(u,v) for u in range(n) for v in range(n) if u != v]
    previous = {}
    motif_hits = 0
    max_motif = None
    for subset in range(1 << len(arcs)):
        selected = [arc for i, arc in enumerate(arcs) if subset & (1 << i)]
        if not connected_digraph(n, selected):
            continue
        rows = [1 << i for i in range(n)]
        for u,v in selected:
            rows[u] |= 1 << v
        measured = direct_count(tuple(rows))
        previous[subset] = measured
        if motif(rows):
            motif_hits += 1
            max_motif = measured if max_motif is None else max(max_motif, measured)
            if n < 4 or measured > 3*(1 << (n-2))-n+1:
                raise AssertionError(('SAT-07', n, rows, measured))
    comparisons = {'equal': 0, 'increase': 0, 'decrease': 0}
    for subset, value in previous.items():
        for position in range(len(arcs)):
            bit = 1 << position
            if subset & bit:
                continue
            delta = previous[subset | bit] - value
            key = 'increase' if delta > 0 else 'decrease' if delta < 0 else 'equal'
            comparisons[key] += 1
    if comparisons['increase']:
        raise AssertionError(('counterexample smaller than stored witness', n, comparisons))
    return {'vertices': n, 'connected_digraphs': len(previous), 'single_arc_extensions': comparisons,
            'SAT_07_motif_hits': motif_hits, 'SAT_07_maximum_observed': max_motif}


def tree_controls(n):
    hit = 0
    maximum = None
    for word in product(range(n), repeat=n-2):
        for signing in range(1 << (n-1)):
            rows = implication_rows(n,word,signing)
            if motif(rows):
                hit += 1
                nonzero, _ = count_hybrid(rows)
                if nonzero > 3*(1 << (n-2))-n+1:
                    raise AssertionError(('SAT-07', n, rows, nonzero))
                maximum = nonzero if maximum is None else max(maximum,nonzero)
    return {'vertices': n, 'tested_labelled_orientations': n**(n-2)*(1 << (n-1)),
            'SAT_07_motif_hits': hit, 'SAT_07_maximum_observed': maximum,
            'SAT_07_upper_bound': 3*(1 << (n-2))-n+1}


def check_shape_histograms():
    ordinary = json.loads((ROOT/'experiments/EA_results.json').read_text())
    labelled = ordinary['hybrid_labelled_oriented_trees'] + [
        json.loads((ROOT/'experiments/EA_tree7.json').read_text())]
    shapes = json.loads((ROOT/'experiments/EA_tree_shapes.json').read_text())
    for a,b in zip(labelled,shapes):
        if ((a['pairs'],a['histogram_nonzero']) !=
                (b['pairs'],b['histogram_label_weighted'])):
            raise AssertionError(('independent tree generators differ', a['pairs']))
    for row in shapes:
        n = row['pairs']
        if n >= 4 and row['second_distinct_nonzero'] != 3*(1 << (n-2))-n+2:
            raise AssertionError(('SAT-05 falsified', n, row['second_distinct_nonzero']))
    return {'histograms_reconciled_for_n': [r['pairs'] for r in labelled],
            'second_extremum_equal_to_candidate_for_n': [r['pairs'] for r in shapes if r['pairs']>=4]}


def run():
    negative = json.loads((ROOT/'counterexamples/SAT_stronger_guesses.json').read_text())
    monotone = negative['SAT-CE-06']
    before = tuple(monotone['tree_rows'])
    after = list(before)
    u,v = monotone['add_arc']
    after[u] |= 1 << v
    values = [direct_count(before), direct_count(tuple(after))]
    if values != monotone['nonempty_residual_counts'] or values[1] <= values[0]:
        raise AssertionError(('SAT-CE-06', values))
    raw = negative['SAT-CE-05']
    rows = tuple(raw['out_star_rows'])
    symbolic = len({(forced,x.bit_count()%2) for x,forced in enumerate(unions(rows))})
    residuals = direct_count(rows)
    if [symbolic,residuals] != raw['symbolic_semantic_counts'] or symbolic-residuals != 1:
        raise AssertionError(('SAT-CE-05', symbolic,residuals))
    return {'version': 1,'independent_truthtable_checks': {'SAT-CE-05': [symbolic,residuals],
                                                        'SAT-CE-06': values},
            'complete_connected_digraph_controls': [digraph_controls(n) for n in range(1,5)],
            'complete_labelled_tree_motif_controls': [tree_controls(n) for n in range(4,7)],
            'independent_generator_check': check_shape_histograms()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',type=Path)
    parser.add_argument('--write',type=Path)
    args = parser.parse_args()
    output = (json.dumps(run(),sort_keys=True,indent=2)+'\n').encode()
    if args.check and args.check.read_bytes() != output:
        raise SystemExit('reproduction mismatch')
    if args.write:
        args.write.write_bytes(output)
    if args.check or args.write:
        print(hashlib.sha256(output).hexdigest())
    else:
        print(output.decode(),end='')


if __name__ == '__main__':
    main()
