import itertools

import pytest

from ordinatics.ordinals import Ordinal
from ordinatics.recursive_ordinals import (
    EPSILON_OMEGA,
    EPSILON_ONE,
    EPSILON_ZERO,
    OMEGA,
    OMEGA_OMEGA,
    ONE,
    RecursiveOrdinal,
    epsilon,
)


def test_indexed_fixed_points_have_stable_identity():
    for e in [EPSILON_ZERO, EPSILON_ONE, EPSILON_OMEGA, epsilon(OMEGA + ONE)]:
        assert OMEGA**e == e
        assert hash(OMEGA**e) == hash(e)
        assert RecursiveOrdinal(((e, 1),)) == e
        assert e != e + ONE
    ordinary_omega = Ordinal.omega_power(1)
    assert epsilon(ordinary_omega) == EPSILON_OMEGA
    assert epsilon(ordinary_omega + 1) == epsilon(OMEGA + ONE)


def test_successor_and_limit_index_sequences_are_different():
    e0, e1, ew = EPSILON_ZERO, EPSILON_ONE, EPSILON_OMEGA
    assert e1.fundamental_sequence(0) == e0 + ONE
    assert e1.fundamental_sequence(1) == OMEGA ** (e0 + ONE)
    assert [ew.fundamental_sequence(k) for k in range(5)] == [epsilon(k) for k in range(1, 6)]
    limit = epsilon(OMEGA * RecursiveOrdinal.from_int(2))
    assert limit.fundamental_sequence(2) == epsilon(OMEGA + RecursiveOrdinal.from_int(3))
    ews = epsilon(OMEGA + ONE)
    for e in [e1, ew, limit, ews]:
        seq = [e.fundamental_sequence(k) for k in range(12)]
        assert all(a < b for a, b in zip(seq, [*seq[1:], e], strict=True))
    assert ews.fundamental_sequence(0) == ew + ONE


def test_compare_large_atoms_without_expanding_towers():
    e0, e1, ew = EPSILON_ZERO, EPSILON_ONE, EPSILON_OMEGA
    vals = [OMEGA_OMEGA, e0, e0+ONE, e1, OMEGA**(e1+ONE), epsilon(10**100), ew, ew+ONE]
    for i, a in enumerate(vals):
        for j, b in enumerate(vals):
            assert (a < b) is (i < j)


def test_arithmetic_across_multiple_fixed_points():
    bases = [EPSILON_ZERO+ONE, EPSILON_ONE+ONE, EPSILON_OMEGA+OMEGA]
    exponents = [ONE, OMEGA, EPSILON_ZERO, EPSILON_ONE]
    for a, b, c in itertools.product(bases, exponents, exponents):
        assert a ** (b + c) == (a**b) * (a**c)
        assert (a**b)**c == a ** (b*c)


def test_index_domain_is_explicit():
    with pytest.raises(ValueError, match="legacy domain"):
        epsilon(OMEGA_OMEGA)
    with pytest.raises(ValueError):
        epsilon(-1)
    with pytest.raises(TypeError):
        epsilon(True)
    with pytest.raises(TypeError):
        RecursiveOrdinal(epsilon_index=0)
