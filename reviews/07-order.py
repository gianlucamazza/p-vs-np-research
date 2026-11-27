"""Independent finite checks for PC-ORDER and its stationary subcase."""
import argparse
import json
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path


def state_checks():
    # Each mask is the set of trees using that specific edge, with red=1, blue=2.
    old_pairs = tuple(combinations(range(3), 2))
    admissible = {state for state in product(range(4), repeat=3)
                  if not any(all(mask & color for mask in state) for color in (1, 2))}

    def choices(state):
        for red, blue in product(range(3), repeat=2):
            edge_colors = dict(zip(old_pairs, state))
            for parent in range(3):
                edge_colors[parent, 3] = int(parent == red) + 2 * int(parent == blue)
            new_faces = []
            exposed = 0
            for u, v in old_pairs:
                face = (edge_colors[u, v], edge_colors[u, 3], edge_colors[v, 3])
                new_faces.append(face)
                exposed += any(sum(bool(mask & color) for mask in face) == 2
                               for color in (1, 2))
            if exposed >= 2:
                yield tuple(new_faces)

    viable = admissible
    counts = [len(viable)]
    for _ in range(4):
        viable = {state for state in admissible
                  if any(all(child in viable for child in faces) for faces in choices(state))}
        counts.append(len(viable))
    return counts


def stationary():
    maps = [f for f in product(range(4), repeat=4) if all(a != f[a] for a in range(4))]
    coverage = []
    for f in maps:
        masks = []
        for a, i, j, k in permutations(range(4)):
            mask = 0
            for b, (u, w) in enumerate(((i, j), (i, k), (j, k))):
                if f[w] == u and f[a] in (u, w):
                    mask |= 1 << b
            masks.append(mask)
        coverage.append(masks)
    histogram = Counter(sum((p | q).bit_count() >= 2 for p, q in zip(first, second))
                        for first, second in combinations_with_replacement(coverage, 2))
    return {"maps": len(maps), "pairs": sum(histogram.values()), "profiles": 24,
            "maximum": max(histogram), "pairs_attaining_maximum": histogram[max(histogram)]}


def run():
    return {"reviewer": "07", "stationary": stationary(), "viable_by_depth": state_checks()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    results = run()
    if args.check and results != json.loads(Path(__file__).with_name("07-order.json").read_text()):
        raise ValueError("order-respecting evidence changed")
    print(json.dumps(results, indent=2, sort_keys=True))
