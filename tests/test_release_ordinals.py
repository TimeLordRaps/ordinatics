"""Bounded ordinal division and natural power regression cases."""

from __future__ import annotations

import itertools

import pytest

from ordinatics.ordinals import OMEGA, ONE, ZERO, Ordinal


def _grid() -> list[Ordinal]:
    return [Ordinal(c) for c in itertools.product(range(3), repeat=3)]


def test_division_reconstructs_on_grid() -> None:
    for a in _grid():
        for b in _grid():
            if not b:
                continue
            q, r = a.divmod(b)
            assert b * q + r == a, (a, b, q, r)
            assert r < b, (a, b, q, r)


def test_division_named_cases() -> None:
    assert (OMEGA * 3 + 5).divmod(OMEGA) == (Ordinal.from_int(3), Ordinal.from_int(5))
    assert (OMEGA + 1).divmod(OMEGA) == (ONE, ONE)
    assert Ordinal.from_int(17).divmod(5) == (Ordinal.from_int(3), Ordinal.from_int(2))
    assert ZERO.divmod(OMEGA) == (ZERO, ZERO)


def test_division_by_zero_raises() -> None:
    with pytest.raises(ValueError):
        OMEGA.divmod(ZERO)


def test_divmod_operator() -> None:
    q, r = divmod(OMEGA * 2 + 3, OMEGA)
    assert OMEGA * q + r == OMEGA * 2 + 3
    assert r < OMEGA


def test_natural_pow_matches_repeated_natural_mul() -> None:
    for alpha in [OMEGA, OMEGA + 1, Ordinal((3, 2, 1)), Ordinal.from_int(2)]:
        expected = ONE
        for n in range(5):
            assert alpha.natural_pow(n) == expected
            expected = expected.natural_mul(alpha)


def test_natural_pow_zero_exponent() -> None:
    assert ZERO.natural_pow(0) == ONE
    assert OMEGA.natural_pow(0) == ONE


def test_natural_power_iteration_composes() -> None:
    # (a natural^2) natural^3 == a natural^6.
    a = OMEGA + 1
    assert a.natural_pow(2).natural_pow(3) == a.natural_pow(6)
