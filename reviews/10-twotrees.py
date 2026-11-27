"""Independent brute verification of triangle covers in fixed-order 2-trees."""

from itertools import combinations
import json


def graphs(n):
    if n == 3:
        yield ((0, 1), (0, 2), (1, 2))
        return
    for smaller in graphs(n - 1):
        for u, v in smaller:
            yield smaller + ((u, n - 1), (v, n - 1))


def triangle_masks(n, edges):
    positions = {e: 1 << j for j, e in enumerate(edges)}
    masks = []
    for vertices in combinations(range(n), 3):
        pairs = list(combinations(vertices, 2))
        if all(e in positions for e in pairs):
            masks.append(sum(positions[e] for e in pairs))
    return masks


def tree_mask(n, edges, indices):
    # Component labels detect a cycle directly as the candidate edges are added.
    components = list(range(n))
    mask = 0
    for j in indices:
        u, v = edges[j]
        old, new = components[u], components[v]
        if old == new:
            return None
        components = [new if c == old else c for c in components]
        mask |= 1 << j
    return mask


def analyze(n, edges):
    triangles = triangle_masks(n, edges)
    # Independent rank check by enumerating all subset sums.
    sums = {0}
    for t in triangles:
        sums |= {value ^ t for value in sums}
    if len(sums) != 1 << (len(edges) - n + 1):
        raise ValueError("triangles do not span the cycle space")
    full = (1 << len(triangles)) - 1
    increment = set()
    spanning = 0
    for indices in combinations(range(len(edges)), n - 1):
        tree = tree_mask(n, edges, indices)
        if tree is None:
            continue
        spanning += 1
        increment.add(sum(
            1 << i for i, t in enumerate(triangles) if (tree & t).bit_count() == 2
        ))
    if not any(a | b == full for a in increment for b in increment):
        raise ValueError("two spanning trees do not suffice")
    return {"spanning_trees": spanning, "triangles": len(triangles),
            "max_in_one_tree": max(mask.bit_count() for mask in increment)}


def main():
    levels = []
    for n in range(3, 8):
        total = single_fails = 0
        for g in graphs(n):
            total += 1
            r = analyze(n, g)
            if r["max_in_one_tree"] < r["triangles"]:
                single_fails += 1
        levels.append({"vertices": n, "fixed_order_graphs": total,
                       "one_tree_insufficient": single_fails})
    # Central triangle 0,1,2; private vertices 3 on 01, 4 on 12, 5 on 02.
    sun = ((0, 1), (0, 2), (1, 2), (0, 3), (1, 3),
           (1, 4), (2, 4), (0, 5), (2, 5))
    explicit = analyze(6, sun)
    if explicit["max_in_one_tree"] != 3 or explicit["triangles"] != 4:
        raise ValueError("3-sun witness mismatch")
    return {"levels": levels, "three_sun": explicit}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))
