"""The upper bounds, decided here without a solver.

The gate checks that every recorded clause is a real solution of the equation,
but on a machine without a solver it reads "unsatisfiable" from the record: a
refutation with most of its clauses missing passed. The clause sets are small
enough to refute in plain Python, so every claimed a(n) is decided again here.
"""
import json
import re
from pathlib import Path

import pytest

import lazy
import verify_all


def split(N, supports):
    """A colouring of 1..N in which no support has one colour, or None.

    A plain search: make every forced move, drop the branch when a support has
    one colour, then try a number both ways. The two colours play the same part,
    so the first number tried needs one colour only.
    """
    masks = [sum(1 << v for v in support) for support in supports]
    stack, first = [(0, 0)], True
    while stack:
        colours, moved, dead = list(stack.pop()), True, False
        while moved and not dead:
            moved = False
            for mask in masks:
                for c in (0, 1):
                    if not mask & colours[1 - c]:
                        free = mask & ~colours[c]
                        if not free:
                            dead = True
                        elif not free & (free - 1):
                            colours[1 - c] |= free
                            moved = True
        if dead:
            continue
        a, b = colours
        weight = {}
        for mask in masks:
            if not (mask & a and mask & b):
                free = mask & ~(a | b)
                share = 4.0 ** -free.bit_count()
                while free:
                    bit = free & -free
                    weight[bit] = weight.get(bit, 0) + share
                    free ^= bit
        if not weight:
            return ''.join('1' if b >> v & 1 else '0' if a >> v & 1 else '01'[v % 2]
                           for v in range(1, N + 1))
        bit = max(weight, key=weight.get)
        stack.append((a | bit, b))
        if not first:
            stack.append((a, b | bit))
        first = False
    return None


def test_split_agrees_with_plain_enumeration():
    for supports in ([[1, 2], [2, 3], [1, 3]], [[1, 2], [2, 3]], [[1, 2, 3], [3, 4]], [],
                     [[1, 2, 3], [1, 4, 5], [2, 4, 6], [3, 5, 6], [1, 6], [2, 5], [3, 4]]):
        words = [f'{i:06b}' for i in range(64)]
        good = [w for w in words if all(len({w[v - 1] for v in s}) == 2 for s in supports)]
        found = split(6, supports)
        assert found in good if good else found is None


@pytest.mark.parametrize(('n', 'a'), sorted(verify_all.LAZY_CLAIMS.items()))
def test_the_committed_clauses_are_real_solutions_and_have_no_colouring(n, a):
    record = json.loads(Path(verify_all.EVID, f'lazy_n{n}_N{a}.json').read_text())
    supports = []
    for j in record['justifications']:
        xs = [v for v, count in j['x'] for _ in range(count)]
        assert len(xs) == n and sum(v * v for v in xs) == j['z'] ** 2
        assert all(type(v) is int and 1 <= v <= a for v in [*xs, j['z']])
        supports.append({*xs, j['z']})
    assert split(a, supports) is None
    # The same search must find a colouring as soon as the number a is left out.
    assert split(a - 1, [s for s in supports if a not in s]) is not None


@pytest.mark.parametrize(('n', 'a'), sorted(verify_all.CLAIMS.items()))
def test_a_term_without_committed_clauses_follows_from_the_equation(n, a):
    """No evidence file is read: a colouring exists at a - 1 and none at a."""
    for N, colourable in ((a - 1, True), (a, False)):
        supports = []
        while (colouring := split(N, supports)) is not None:
            hit = lazy.mono_solution(colouring, n)
            if hit is None:
                break
            _colour, xs, z = hit
            assert len(xs) == n and sum(v * v for v in xs) == z * z
            assert all(1 <= v <= N for v in [*xs, z])
            supports.append({*xs, z})
        assert (colouring is not None) is colourable, f'a({n}) = {a} is wrong at N = {N}'


def test_the_readme_states_the_claimed_values_and_no_others():
    text = (Path(verify_all.HERE).parent / 'README.md').read_text(encoding='utf-8')
    rows = ''.join(line for line in text.splitlines(True) if line.startswith('| a('))
    stated = {int(n): int(a) for n, a in re.findall(r'a\((\d+)\) = (\d+)', rows)}
    assert stated == {**verify_all.CLAIMS, **verify_all.LAZY_CLAIMS}
