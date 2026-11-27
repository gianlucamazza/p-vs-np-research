"""Uniform ordered CNF decision by exact clause masks plus finite semantic controls."""
from __future__ import annotations

from itertools import groupby
from typing import Iterable, Sequence

DEAD = -1


def binary_size(n: int, clauses: Sequence[Sequence[int]], order: Sequence[int]) -> int:
    """Bits in the documented self-delimiting CNF + explicit permutation encoding."""
    def gamma_size(value: int) -> int:
        return 2 * value.bit_length() - 1

    width = max(1, n.bit_length())
    return (gamma_size(n + 1) + gamma_size(len(clauses) + 1) + len(order) * width
            + sum(gamma_size(len(clause) + 1) + len(clause) * (width + 1)
                  for clause in clauses))


def frontier_profile(n: int, clauses: Sequence[Sequence[int]], order: Sequence[int]) -> dict:
    """Count all states at all layers, including a single absorbing dead state."""
    if n < 0 or sorted(order) != list(range(1, n + 1)):
        raise ValueError('the order must be a permutation of the declared variables')
    k = {variable: i for i, variable in enumerate(order)}
    satisfied = [[0, 0] for _ in order]
    closes = [0] * n
    has_empty = False
    for j, clause in enumerate(clauses):
        if not clause:
            has_empty = True
            continue
        last = -1
        for literal in clause:
            if not 1 <= abs(literal) <= n:
                raise ValueError('literal is outside the declared range')
            position = k[abs(literal)]
            satisfied[position][literal > 0] |= 1 << j
            last = max(last, position)
        closes[last] |= 1 << j

    states = [DEAD] if has_empty else [(1 << len(clauses)) - 1]
    initial_size = len(states)
    initial_dead = DEAD in states
    widths = [initial_size]
    dead = [initial_dead]
    transitions = 0
    mask_transitions = 0
    for satisfied_by, closing in zip(satisfied, closes):
        successors = []
        for mask in states:
            transitions += 2
            if mask == DEAD:
                successors.extend((DEAD, DEAD))
                continue
            mask_transitions += 2
            for assigned in (0, 1):
                remaining = mask & ~satisfied_by[assigned]
                successors.append(DEAD if (remaining & closing) else remaining)
        successors.sort()
        states = [value for value, _ in groupby(successors)]
        widths.append(len(states))
        dead.append(states[0] == DEAD)
    return {'sat': 0 in states, 'widths': widths, 'dead_at_cut': dead,
            'transitions': transitions, 'nondead_source_transitions': mask_transitions,
            'input_bits': binary_size(n, clauses, order)}


def equality_cnf(m: int) -> tuple[tuple[int, int], ...]:
    if m < 0:
        raise ValueError('the number of pairs must be nonnegative')
    return tuple(clause for i in range(1, m + 1)
                 for clause in ((-i, m + i), (i, -(m + i))))


def equality_profiles(m: int, order: Sequence[int]) -> tuple[list[int], list[bool]]:
    seen: set[int] = set()
    widths = []
    dead_at_cut = []
    for cut in range(len(order) + 1):
        open_pairs = sum((i in seen) != (m + i in seen) for i in range(1, m + 1))
        closed_pair = any(i in seen and m + i in seen for i in range(1, m + 1))
        widths.append((1 << open_pairs) + int(closed_pair))
        dead_at_cut.append(closed_pair)
        if cut < len(order):
            seen.add(order[cut])
    return widths, dead_at_cut


def rank_f2(columns: Iterable[int]) -> int:
    basis: dict[int, int] = {}
    for value in columns:
        if value < 0:
            raise ValueError('columns must be unsigned bit vectors')
        while value:
            pivot = value.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = value
                break
            value ^= basis[pivot]
    return len(basis)


def affine_profile(columns: Sequence[int], rhs: int, cut: int) -> tuple[int, bool]:
    """Number of nonzero residuals, followed by existence of the zero residual."""
    if not 0 <= cut <= len(columns) or rhs < 0:
        raise ValueError('bad cut or right-hand side')
    r_all = rank_f2(columns)
    if rank_f2([*columns, rhs]) != r_all:
        return 0, True
    left_rank = rank_f2(columns[:cut])
    d = left_rank + rank_f2(columns[cut:]) - r_all
    return 1 << d, left_rank > d
