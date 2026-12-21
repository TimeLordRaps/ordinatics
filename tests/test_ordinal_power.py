import itertools

import pytest

from ordinatics import OMEGA, ONE, ZERO, Ordinal


def test_original_counterexample_and_multiple_omega_blocks():
    two = Ordinal.from_int(2)
    assert two.pow_ordinal(OMEGA) == OMEGA
    assert two.pow_ordinal(OMEGA * 3 + 4) == OMEGA**3 * 16


def test_zero_and_one_at_successor_and_limit_exponents():
    for e in (1, OMEGA, OMEGA + 1, OMEGA**4 + 3):
        assert ZERO.pow_ordinal(e) == ZERO
        assert ONE.pow_ordinal(e) == ONE
    assert ZERO.pow_ordinal(ZERO) == ONE


def test_rough_boundary_is_exact_for_representable_inputs():
    two = Ordinal.from_int(2)
    for x in (OMEGA**2, OMEGA**2 + 3, OMEGA**4 + OMEGA):
        with pytest.raises(ValueError, match="leaves the domain"):
            two.pow_ordinal(x)
    for b in (OMEGA, OMEGA + 1, OMEGA**2 + 7):
        for e in (OMEGA, OMEGA + 1, OMEGA**2):
            with pytest.raises(ValueError, match="leaves the domain"):
                b.pow_ordinal(e)
    assert two.pow_ordinal(OMEGA * 101) == OMEGA**101


def test_differential_successor_reference_for_112_infinite_exponents():
    for n, block, tail in itertools.product(range(2, 6), range(1, 5), range(7)):
        base = Ordinal.from_int(n)
        ref = ONE
        for _ in range(block):
            ref = ref * OMEGA
        for _ in range(tail):
            ref = ref * base
        assert base.pow_ordinal(OMEGA * block + tail) == ref


def test_exponent_addition_law_for_192_bounded_cases():
    exps = (ZERO, ONE, Ordinal.from_int(4), OMEGA, OMEGA + 2, OMEGA * 3 + 4, OMEGA * 2, OMEGA + 6)
    for n, a, b in itertools.product((2, 3, 5), exps, exps):
        base = Ordinal.from_int(n)
        assert base.pow_ordinal(a + b) == base.pow_ordinal(a) * base.pow_ordinal(b)


def test_finite_exponent_api_is_unchanged():
    for base, e in itertools.product((ZERO, ONE, Ordinal.from_int(3), OMEGA + 2), range(7)):
        assert base.pow_ordinal(e) == base ** e == base.pow_ordinal(Ordinal.from_int(e))
    with pytest.raises(TypeError):
        OMEGA ** OMEGA


def test_bad_exponents_are_not_coerced():
    for e in (True, 2.0, "2", None):
        with pytest.raises(TypeError):
            OMEGA.pow_ordinal(e)
    with pytest.raises(ValueError):
        OMEGA.pow_ordinal(-1)
