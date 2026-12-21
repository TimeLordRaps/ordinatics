import itertools

import pytest

from ordinatics.recursive_ordinals import (
    MAX_INFINITE_BASE_TAIL,
    OMEGA,
    OMEGA_OMEGA,
    ONE,
    ZERO,
    RecursiveOrdinal,
)

n = RecursiveOrdinal.from_int


def test_non_monomial_powers_at_limits_and_successors():
    a = OMEGA + ONE
    assert a**OMEGA == OMEGA_OMEGA
    assert a ** (OMEGA + ONE) == OMEGA_OMEGA * a
    assert a ** (OMEGA * n(2)) == OMEGA ** (OMEGA * n(2))
    b = OMEGA ** n(3) + OMEGA * n(2) + ONE
    assert b ** (OMEGA + n(2)) == OMEGA_OMEGA * (b * b)
    assert (OMEGA_OMEGA + ONE) ** OMEGA == OMEGA ** (OMEGA * OMEGA)
    assert (OMEGA * n(3) + n(7)) ** OMEGA_OMEGA == OMEGA ** OMEGA_OMEGA


def test_finite_exponents_vs_successor_recursion():
    for a in [ZERO, ONE, OMEGA + ONE, OMEGA_OMEGA + OMEGA * n(2) + n(7)]:
        expected = ONE
        for k in range(20):
            assert a ** n(k) == expected
            expected *= a


def test_noncommutative_power_laws():
    bases = [n(2), OMEGA + ONE, OMEGA * n(2), OMEGA_OMEGA + OMEGA + ONE]
    exponents = [ZERO, ONE, n(3), OMEGA, OMEGA + ONE, OMEGA * n(2), OMEGA_OMEGA]
    for a, b, c in itertools.product(bases, exponents, exponents):
        assert a ** (b + c) == (a**b) * (a**c)
        assert (a**b) ** c == a ** (b * c)


def test_fundamental_sequence_canonical_examples():
    for k in range(12):
        assert OMEGA.fundamental_sequence(k) == n(k + 1)
        assert OMEGA_OMEGA.fundamental_sequence(k) == OMEGA ** n(k + 1)
        assert (OMEGA_OMEGA * n(2)).fundamental_sequence(k) == (
            OMEGA_OMEGA + OMEGA ** n(k + 1)
        )
    for limit in [OMEGA, OMEGA + OMEGA, OMEGA_OMEGA, OMEGA ** OMEGA_OMEGA]:
        seq = [limit.fundamental_sequence(k) for k in range(12)]
        assert all(a < b for a, b in zip(seq, [*seq[1:], limit], strict=True))
        for a in [n(2), OMEGA + ONE, OMEGA_OMEGA + ONE]:
            assert all(a ** part < a**limit for part in seq)


def test_guard_and_nonlimit_rejection():
    with pytest.raises(ValueError, match="finite exponent tail"):
        (OMEGA + ONE) ** n(MAX_INFINITE_BASE_TAIL + 1)
    for value in [ZERO, ONE, OMEGA + ONE]:
        with pytest.raises(ValueError, match="limit"):
            value.fundamental_sequence(0)
    with pytest.raises(TypeError):
        OMEGA.fundamental_sequence(True)
    with pytest.raises(ValueError):
        OMEGA.fundamental_sequence(-1)
