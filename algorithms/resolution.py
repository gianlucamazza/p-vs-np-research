"""Exact, untrusted, bounded-width resolution search and a small witness checker."""

from itertools import combinations


def clause(literals, variables):
    if not isinstance(literals, (list, tuple)):
        raise ValueError("literals must be an array")
    if any(type(x) is not int or not 1 <= abs(x) <= variables for x in literals):
        raise ValueError("literal outside declared alphabet")
    result = frozenset(literals)
    if any(-x in result for x in result):
        raise ValueError("tautological clause outside the normalized corpus")
    return result


def encode(c):
    return sorted(c, key=lambda x: (abs(x), x < 0))


def resolve(a, b, pivot):
    if pivot not in a or -pivot not in b:
        raise ValueError("parents lack complementary pivot")
    result = (a - {pivot}) | (b - {-pivot})
    if any(-x in result for x in result):
        return None
    return result


def check_certificate(variables, formula, steps):
    """Only earlier lines may be used. The last line must be empty."""
    if type(variables) is not int or variables < 0:
        raise ValueError("invalid variable count")
    if not isinstance(formula, (list, tuple)) or not isinstance(steps, (list, tuple)):
        raise ValueError("formula and proof must be arrays")
    formula = [clause(c, variables) for c in formula]
    lines = []
    for step in steps:
        if not isinstance(step, dict):
            raise ValueError("malformed line")
        if "clause" not in step:
            raise ValueError("missing claimed clause")
        target = clause(step["clause"], variables)
        if set(step) == {"input", "clause"}:
            i = step["input"]
            if type(i) is not int or not 0 <= i < len(formula) or target != formula[i]:
                raise ValueError("invalid input line")
        elif set(step) == {"parents", "pivot", "clause"}:
            if not isinstance(step["parents"], (list, tuple)) or len(step["parents"]) != 2:
                raise ValueError("two parents required")
            i, j = step["parents"]
            if any(type(n) is not int or not 0 <= n < len(lines) for n in (i, j)):
                raise ValueError("reference is not an earlier line")
            p = step["pivot"]
            if type(p) is not int or resolve(lines[i], lines[j], p) != target:
                raise ValueError("incorrect resolvent")
        else:
            raise ValueError("unknown proof rule")
        lines.append(target)
    if not lines or lines[-1]:
        raise ValueError("proof does not end in the empty clause")
    return True


def search(variables, formula, width):
    """Return a refutation or None after saturation of admitted clauses."""
    known = []
    index = set()
    steps = []
    for i, literals in enumerate(formula):
        c = clause(literals, variables)
        if c not in index and len(c) <= width:
            if not c:
                return [{"input": i, "clause": []}]
            known.append(c)
            index.add(c)
            steps.append({"input": i, "clause": encode(c)})
    right = 0
    while right < len(known):
        for left in range(right):
            for p in sorted(known[left]):
                if -p not in known[right]:
                    continue
                resolvent = resolve(known[left], known[right], p)
                if resolvent is None or len(resolvent) > width or resolvent in index:
                    continue
                index.add(resolvent)
                known.append(resolvent)
                steps.append({"parents": [left, right], "pivot": p, "clause": encode(resolvent)})
                if not resolvent:
                    return steps
        right += 1
    return None


def proper_binary_clauses(n):
    return [[a * i, b * j] for i, j in combinations(range(1, n + 1), 2)
            for a in (1, -1) for b in (1, -1)]
