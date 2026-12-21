import itertools

import pytest

from ordinatics.recursive_ordinals import (
    EPSILON_ZERO,
    MAX_CNF_DEPTH,
    OMEGA,
    OMEGA_OMEGA,
    ONE,
    ZERO,
    RecursiveOrdinal,
)

n = RecursiveOrdinal.from_int


def test_atom_has_one_canonical_identity():
    e = EPSILON_ZERO
    expanded = RecursiveOrdinal(((e, 1),))
    assert expanded == e and hash(expanded) == hash(e)
    assert e.cnf_terms == ((e, 1),)
    assert e != ZERO and OMEGA_OMEGA < e
    assert OMEGA ** e == e
    assert n(2) ** e == e
    assert e.is_limit
    with pytest.raises(ValueError):
        e.predecessor()
    with pytest.raises(ValueError):
        e.to_int()
    with pytest.raises(ValueError):
        e.to_legacy()
    with pytest.raises(ValueError):
        RecursiveOrdinal(((ONE, 1),), epsilon_index=e.epsilon_index)


def test_arithmetic_across_boundary():
    e = EPSILON_ZERO
    assert ONE + e == e < e + ONE
    assert (e + ONE).predecessor() == e
    assert OMEGA * e == e < e * OMEGA
    assert e + e == e * n(2)
    assert e * (e + ONE) == OMEGA ** (e + e) + e
    assert OMEGA ** (e + ONE) == e * OMEGA
    assert (OMEGA + ONE) ** e == e
    assert (e + ONE) ** OMEGA == OMEGA ** (e * OMEGA)


def test_fundamental_sequence_at_and_above_atom():
    e = EPSILON_ZERO
    a = [e.fundamental_sequence(k) for k in range(10)]
    assert a[:3] == [OMEGA, OMEGA_OMEGA, OMEGA ** OMEGA_OMEGA]
    assert all(x < y for x, y in zip(a, [*a[1:], e], strict=True))
    for k, term in enumerate(a):
        assert (e + e).fundamental_sequence(k) == e + term
        assert (e * OMEGA).fundamental_sequence(k) == e * n(k + 1)
    with pytest.raises(ValueError, match="depth"):
        e.fundamental_sequence(MAX_CNF_DEPTH)


def test_comparison_and_laws_on_both_sides():
    e = EPSILON_ZERO
    ordered = [ZERO, ONE, OMEGA, OMEGA_OMEGA, e, e + ONE, e * n(2), e * OMEGA, e * e]
    for i, a in enumerate(ordered):
        for j, b in enumerate(ordered):
            assert (a < b) == (i < j)
    for a, b, c in itertools.product(ordered[1:], repeat=3):
        assert (a + b) + c == a + (b + c)
        assert (a * b) * c == a * (b * c)
        assert a * (b + c) == a * b + a * c
