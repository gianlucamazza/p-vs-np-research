"""A07 verification of finite NOR minima and signed-cycle traces, without author imports."""
import json
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def nor_census():
    universe = frozenset(product(range(2), repeat=2))
    initial = [frozenset(point for point in universe if point[0]),
               frozenset(point for point in universe if point[1]), frozenset(), universe]
    by_result = {f: 0 for f in initial}
    counts = [0] * 6
    wires = list(initial)

    def visit(depth):
        counts[depth] += 1
        if depth == 5:
            return
        # Enumerate physical input indices, keeping duplicate signals and repeated gates.
        length = len(wires)
        for i in range(length):
            for j in range(i + 1):
                out = universe.difference(wires[i], wires[j])
                new_depth = depth + 1
                if by_result.get(out, 6) > new_depth:
                    by_result[out] = new_depth
                wires.append(out)
                visit(new_depth)
                wires.pop()

    def mask(truth):
        return sum(1 << (2 * x + y) for x, y in truth)

    visit(0)
    minima = sorted((mask(f), n) for f, n in by_result.items())
    stored = json.loads((ROOT / "benchmarks/MC_results.json").read_text())
    archived = sorted((entry["mask"], entry["min_gates"]) for entry in stored["truth_tables"])
    if minima != archived or len(minima) != 16:
        raise ValueError(("minima", minima, archived))
    for entry in stored["truth_tables"]:
        prog = entry["witness"]
        signals = list(initial)
        for i, j in prog["gates"]:
            if type(i) is not int or type(j) is not int or min(i, j) < 0 or max(i, j) >= len(signals):
                raise ValueError(("invalid gates", prog))
            signals.append(universe.difference(signals[i], signals[j]))
        out = prog["output"]
        if (type(out) is not int or not 0 <= out < len(signals)
                or mask(signals[out]) != entry["mask"] or len(prog["gates"]) != entry["min_gates"]):
            raise ValueError(("witness", entry))
    return {"exact_program_counts": counts, "minima_in_mask_order": [size for _, size in minima],
            "witnesses_rechecked": len(minima)}


def trace_census():
    observed = []
    for n in range(3, 9):
        counts = {}
        for labels in product(range(2), repeat=n):
            # Directly count assignments of the vertices at this particular signing.
            truth = sum(all((assignment[i] != assignment[(i + 1) % n]) == bool(label)
                            for i, label in enumerate(labels))
                        for assignment in product(range(2), repeat=n))
            # Compose both trajectories separately. The trace counts fixed starting points.
            swap = (1, 0)
            terminal = [0, 1]
            for label in labels:
                if label:
                    terminal = [swap[state] for state in terminal]
            fixed = sum(start == end for start, end in enumerate(terminal))
            if fixed != truth or truth not in {0, 2}:
                raise ValueError((n, labels, fixed, truth))
            counts[truth] = counts.get(truth, 0) + 1
        observed.append({"vertices": n, "signings": 2 ** n,
                         "trace_0": counts.get(0, 0), "trace_2": counts.get(2, 0)})
    archived = json.loads((ROOT / "benchmarks/transfer.json").read_text())["rows"]
    if observed != archived:
        raise ValueError(("cycle archive", observed, archived))
    return {"signings": sum(row["signings"] for row in observed),
            "trace_0": sum(row["trace_0"] for row in observed),
            "trace_2": sum(row["trace_2"] for row in observed)}


if __name__ == "__main__":
    print(json.dumps({"MC-CENSUS-2": nor_census(), "PC-TRACE": trace_census()}, sort_keys=True))
