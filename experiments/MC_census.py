"""Exact gate-count census for single-output NOR circuits on two input bits."""

import argparse
import json
from itertools import combinations_with_replacement, product
from pathlib import Path

MASK = 15
# Bit i represents row i in the order 00, 01, 10, 11.
FREE = (12, 10, 0, 15)  # x, y, zero, one
EXPECTED = Path(__file__).resolve().parents[1] / "benchmarks" / "MC_results.json"


def signal_search():
    """Each retained program supplies a path to the given set of signals."""
    frontier = {tuple(sorted(FREE)): ()}
    witnesses = {signal: () for signal in FREE}
    layer_sizes = [1]
    while len(witnesses) < MASK + 1:
        following = {}
        for signals, history in sorted(frontier.items()):
            for left, right in combinations_with_replacement(signals, 2):
                result = (~(left | right)) & MASK
                if result in signals:
                    continue
                extension = history + ((left, right),)
                successor = tuple(sorted((*signals, result)))
                following.setdefault(successor, extension)
                witnesses.setdefault(result, extension)
        if not following:
            raise RuntimeError("Some truth tables are unreachable")
        layer_sizes.append(len(following))
        frontier = following
    return witnesses, layer_sizes


def as_program(target, path):
    names = {signal: number for number, signal in enumerate(FREE)}
    gates = []
    for left, right in path:
        gates.append([names[left], names[right]])
        names[(~(left | right)) & MASK] = len(FREE) + len(gates) - 1
    return {"gates": gates, "output": names[target]}


def run_rows(program):
    """Evaluate a named-wire program on ordinary Boolean inputs, one row at a time."""
    table = []
    for x, y in product((False, True), repeat=2):
        signals = [x, y, False, True]
        for left, right in program["gates"]:
            if not (0 <= left < len(signals) and 0 <= right < len(signals)):
                raise ValueError("Witness contains a forward or invalid wire")
            signals.append(not (signals[left] or signals[right]))
        out = program["output"]
        if not 0 <= out < len(signals):
            raise ValueError("Invalid output wire")
        table.append(int(signals[out]))
    return table


def enumerate_programs(upper):
    """Enumerate every ordered wire-pair program, allowing duplicate values and gates."""
    rows = tuple(product((False, True), repeat=2))
    initial = [sum(int(row[col]) << index for index, row in enumerate(rows))
               for col in (0, 1)]
    initial.extend((0, (1 << len(rows)) - 1))
    # Truth semantics independent of the mask-level transition used by signal_search.
    tables = [tuple(bool(code & (1 << row)) for row in range(4)) for code in range(16)]
    nor = [[sum(int(not (a or b)) << row for row, (a, b) in enumerate(zip(u, v)))
            for v in tables] for u in tables]
    outputs = [set(initial) for _ in range(upper + 1)]
    counts = [0] * (upper + 1)

    def extend(wires, size):
        counts[size] += 1
        if size:
            outputs[size].add(wires[-1])
        if size < upper:
            for left in wires:
                for right in wires:
                    # Even when the truth value repeats, each physical wire is a choice.
                    extend(wires + (nor[left][right],), size + 1)

    extend(tuple(initial), 0)
    for size in range(1, upper + 1):
        outputs[size].update(outputs[size - 1])
    return counts, outputs


def census():
    witnesses, layer_sizes = signal_search()
    max_gates = max(map(len, witnesses.values()))
    counts, lower = enumerate_programs(max_gates - 1)
    for size, outputs in enumerate(lower):
        predicted = {table for table, path in witnesses.items() if len(path) <= size}
        if predicted != outputs:
            raise ValueError(f"Exhaustive lower bound disagrees at {size} gates")
    minimal = []
    for mask, path in sorted(witnesses.items()):
        program = as_program(mask, path)
        rows = run_rows(program)
        if sum(bit << i for i, bit in enumerate(rows)) != mask:
            raise ValueError(f"Invalid witness for mask {mask}")
        minimal.append({"mask": mask, "table": "".join(map(str, rows)),
                        "min_gates": len(path), "witness": program})
    return {
        "claim_id": "MC-CENSUS-2", "version": "1.0.0",
        "model": {"inputs": 2, "free_wires": ["x", "y", "0", "1"],
                  "basis": "binary NOR", "cost": "total number of gates",
                  "fan_out": "unrestricted", "output": "one existing wire",
                  "truth_table_row_order": ["00", "01", "10", "11"]},
        "truth_tables": minimal, "state_count_by_gate_count": layer_sizes,
        "minima_histogram": [sum(len(path) == s for path in witnesses.values())
                             for s in range(max_gates + 1)],
        "independent_enumeration": {
            "description": "all ordered straight-line programs; both wire orders and duplicate signals included",
            "programs_by_gate_count": counts,
            "attainable_by_at_most": [sorted(signals) for signals in lower]},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--check", action="store_true", help="verify archived results")
    choices.add_argument("--write", action="store_true", help="regenerate archived results")
    args = parser.parse_args()
    result = census()
    data = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if EXPECTED.read_text() != data:
            raise SystemExit("Census differs from benchmarks/MC_results.json")
        print("MC-CENSUS-2: all 16 minima and witnesses verified")
    elif args.write:
        EXPECTED.write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
