import itertools

import pytest

from ordinatics.ordinals import Ordinal
from ordinatics.recursive_ordinals import (
    MAX_CNF_DEPTH,
    MAX_LEGACY_DEGREE,
    OMEGA,
    OMEGA_OMEGA,
    ONE,
    ZERO,
    RecursiveOrdinal,
)

n = RecursiveOrdinal.from_int


def test_exact_towers_and_noncommutativity():
    tower = OMEGA ** OMEGA_OMEGA
    assert OMEGA < OMEGA_OMEGA < tower
    assert OMEGA_OMEGA + ONE > OMEGA_OMEGA
    assert ONE + OMEGA_OMEGA == OMEGA_OMEGA
    assert OMEGA_OMEGA * OMEGA == OMEGA ** (OMEGA + ONE)
    # Do not confuse right-associated towers with an ordinal product in the exponent.
    assert OMEGA_OMEGA ** OMEGA == OMEGA ** (OMEGA * OMEGA) < tower


def test_finite_base_crosses_legacy_boundary():
    assert n(2) ** (OMEGA ** n(2)) == OMEGA_OMEGA
    assert n(2) ** (OMEGA ** n(2) + n(3)) == OMEGA_OMEGA * n(8)
    assert n(2) ** OMEGA_OMEGA == OMEGA ** OMEGA_OMEGA
    assert ZERO ** ZERO == ONE
    assert ZERO ** OMEGA == ZERO
    assert ONE ** OMEGA_OMEGA == ONE
    assert (OMEGA_OMEGA + ONE) ** ONE == OMEGA_OMEGA + ONE
    assert (OMEGA_OMEGA + ONE) ** OMEGA == OMEGA ** (OMEGA * OMEGA)


def test_compare_and_arithmetic_legacy_parity():
    small = [Ordinal(t) for t in itertools.product(range(3), repeat=3)]
    for a, b in itertools.product(small, repeat=2):
        x, y = map(RecursiveOrdinal.from_legacy, (a, b))
        assert x.to_legacy() == a
        assert (x < y) == (a < b)
        assert (x + y).to_legacy() == a + b
        assert (x * y).to_legacy() == a * b


def test_low_exponent_parity():
    for base, c, tail in itertools.product(range(6), range(6), range(6)):
        legacy = Ordinal((tail, c))
        exponent = RecursiveOrdinal.from_legacy(legacy)
        assert (n(base) ** exponent).to_legacy() == Ordinal.from_int(base).pow_ordinal(legacy)


def test_reject_noncanonical_and_out_of_domain():
    with pytest.raises(ValueError):
        RecursiveOrdinal(((ONE, 1), (ONE, 2)))
    with pytest.raises(ValueError):
        RecursiveOrdinal(((ZERO, 1), (ONE, 2)))
    with pytest.raises(TypeError):
        RecursiveOrdinal(((ONE, True),))
    with pytest.raises(ValueError):
        OMEGA_OMEGA.to_legacy()
    with pytest.raises(ValueError, match="allocation"):
        (OMEGA ** n(MAX_LEGACY_DEGREE + 1)).to_legacy()
    with pytest.raises(ValueError, match="budget"):
        n(2) ** n(1_000_000)


def test_nesting_boundary():
    item = ZERO
    for _ in range(MAX_CNF_DEPTH):
        item = OMEGA ** item
    assert item.depth == MAX_CNF_DEPTH
    with pytest.raises(ValueError, match="depth"):
        OMEGA ** item
