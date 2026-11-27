"""Exhaust the 256 normalized two-variable formulas. Emit canonical evidence."""
import argparse
import json
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from algorithms.resolution import check_certificate, proper_binary_clauses, search


def sat(f):
    for bits in product([False, True], repeat=2):
        if all(any(bits[abs(x) - 1] == (x > 0) for x in c) for c in f):
            return True
    return False


def run():
    vocab = [[1], [-1], [2], [-2]] + proper_binary_clauses(2)
    counts = {"formulas": 0, "satisfiable": 0, "unsatisfiable": 0,
              "minimal_unsatisfiable": 0, "unit_free_unsatisfiable": 0,
              "accepted_certificates": 0}
    witness = None
    for mask in range(1 << len(vocab)):
        formula = [cl for i, cl in enumerate(vocab) if mask & (1 << i)]
        yes = sat(formula)
        proof = search(2, formula, width=2)
        if yes != (proof is None):
            raise RuntimeError(f"disagreement on {mask}")
        counts["formulas"] += 1
        counts["satisfiable" if yes else "unsatisfiable"] += 1
        if yes:
            continue
        check_certificate(2, formula, proof)
        counts["accepted_certificates"] += 1
        if all(sat(formula[:i] + formula[i + 1:]) for i in range(len(formula))):
            counts["minimal_unsatisfiable"] += 1
        if all(len(c) == 2 for c in formula):
            counts["unit_free_unsatisfiable"] += 1
            witness = {"variables": 2, "clauses": formula, "certificate": proof}
    return {"claim": "RES-01", "domain": "sets of nonempty, nontautological clauses on 2 variables",
            "counts": counts, "counterexample": witness}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = run()
    if args.check:
        saved = json.loads((ROOT / "benchmarks/resolution.json").read_text())
        if saved != result:
            raise SystemExit("resolution evidence mismatch")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
