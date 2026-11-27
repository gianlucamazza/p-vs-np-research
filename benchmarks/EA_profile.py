"""Measure deterministic work, untraced wall time and a separate traced allocation run."""
from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'algorithms'))
from SAT_frontier import equality_cnf, frontier_profile


def measure(m, interleaved, repetitions):
    variables = 2*m
    order = ([v for i in range(1,m+1) for v in (i,i+m)]
             if interleaved else list(range(1,variables+1)))
    formula = equality_cnf(m)
    durations = []
    for _ in range(repetitions):
        gc.collect()
        start = perf_counter_ns()
        result = frontier_profile(variables, formula, order)
        durations.append(perf_counter_ns() - start)
    gc.collect()
    tracemalloc.start()
    try:
        replay = frontier_profile(variables, formula, order)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    if result != replay:
        raise AssertionError('the same instance gave different exact metrics')
    return {'pairs': m, 'order': 'adjacent_pairs' if interleaved else 'all_x_first',
            'input_bits': result['input_bits'], 'variables': variables,
            'clauses': len(formula), 'literal_occurrences': sum(map(len, formula)),
            'peak_states': max(result['widths']), 'individual_cut_widths': result['widths'],
            'transitions': result['transitions'],
            'nondead_source_transitions': result['nondead_source_transitions'],
            'wall_ns_untraced': durations, 'wall_ns_median': int(median(durations)),
            'peak_python_allocation_bytes_separate_run': peak}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', type=Path)
    p.add_argument('--compare-structure', type=Path)
    args = p.parse_args()
    results = [measure(m, interleaved, 3) for m in (2,4,6,8,10,12,14,16)
               for interleaved in (False,True)]
    observation = {'python': sys.version, 'implementation': platform.python_implementation(),
                   'os': platform.system(), 'architecture': platform.machine(),
                   'clock': 'perf_counter_ns; GC collected before each timing',
                   'memory_scope': 'peak Python allocations traced during a separate call; input construction excluded',
                   'samples_per_timing': 3, 'observations': results}
    if args.compare_structure:
        previous = json.loads(args.compare_structure.read_text())['observations']
        def exact(rows):
            return [{k:v for k,v in row.items() if not k.startswith(('wall_ns','peak_python'))}
                    for row in rows]
        if exact(previous) != exact(results):
            raise SystemExit('deterministic benchmark metrics differ')
    if args.write:
        args.write.write_text(json.dumps(observation, indent=2, sort_keys=True)+'\n')
    elif not args.compare_structure:
        print(json.dumps(observation, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
