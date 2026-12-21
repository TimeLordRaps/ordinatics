from fractions import Fraction

import pytest

from ordinatics.hyperreal_system import (
    EPSILON,
    H,
    HorizonIndex,
    IndexFrame,
    OrdinalIndex,
    ScaleIndex,
    leading_term,
    polynomial_derivative,
    polynomial_right_sum,
    sample,
    standard_part,
    two_sided_limit,
)
from ordinatics.infinitesimals import Infinitesimal
from ordinatics.recursive_ordinals import EPSILON_OMEGA, OMEGA


def test_one_frame_preserves_separate_kinds():
    frame = IndexFrame(OrdinalIndex(1, OMEGA), ScaleIndex(2), HorizonIndex(2, 1))
    assert frame.ordinal.resolve() == EPSILON_OMEGA
    assert frame.scale.resolve() == EPSILON**2
    assert frame.horizon.resolve() == 2 * H + 1
    assert polynomial_derivative((0, 0, 1), 3, frame=frame).frame is frame
    integral = polynomial_right_sum((0, 1), frame=frame)
    assert integral.frame is frame
    assert integral.right_sum.remainder_leading_term == (Fraction(1, 4), ScaleIndex(1))
    with pytest.raises(TypeError, match="frame slot"):
        IndexFrame(horizon=frame.ordinal)
    with pytest.raises(TypeError):
        EPSILON + frame.ordinal.resolve()
    with pytest.raises(ValueError, match="levels"):
        OrdinalIndex(2, OMEGA)


def test_standard_part_residual_and_pole():
    for value in [-2, 0, 3, Fraction(1, 7)]:
        receipt = standard_part(value + EPSILON**2)
        assert receipt.value == value and receipt.remainder == EPSILON**2
        assert receipt.exact == receipt.value + receipt.remainder
    assert standard_part(Infinitesimal((0, 2), (0, 4))).value == Fraction(1, 2)
    assert leading_term(H + 1) == (Fraction(1), ScaleIndex(-1))
    assert standard_part(EPSILON - EPSILON).remainder_leading_term is None
    with pytest.raises(ValueError, match="unbounded"):
        standard_part(H)
    with pytest.raises(ZeroDivisionError):
        sample(1 / (EPSILON - Fraction(1, 2)), 2)


def test_signed_difference_quotients_and_cusp():
    r = polynomial_derivative((0, 0, 1), 3)
    assert r.value == 6
    assert r.left.exact == 6 - EPSILON and r.right.exact == 6 + EPSILON
    cusp = two_sided_limit(Infinitesimal((-1,)), Infinitesimal((1,)))
    assert (cusp.left.value, cusp.right.value, cusp.value) == (-1, 1, None)
    for power in range(1, 7):
        at = Fraction(-2, 3)
        assert polynomial_derivative((0,) * power + (1,), at).value == power * at**(power-1)


def test_riemann_sums_match_finite_direct_evaluations():
    for horizon in [HorizonIndex(), HorizonIndex(2, 1)]:
        frame = IndexFrame(horizon=horizon)
        for power in range(5):
            r = polynomial_right_sum((0,) * power + (1,), frame=frame)
            assert r.right_sum.value == Fraction(1, power + 1)
            for n in range(1, 10):
                m = horizon.slope * n + horizon.offset
                expected = sum(Fraction(j, m)**power for j in range(1, m+1)) / m
                assert sample(r.right_sum.exact, n) == expected
        assert polynomial_right_sum((0, 1), frame=frame).right_sum.remainder == (
            1 / (2 * horizon.resolve())
        )


def test_float_rejection_and_horizons_not_identified():
    assert HorizonIndex().resolve() < HorizonIndex(2).resolve()
    assert standard_part(1 / HorizonIndex(2).resolve()).value == 0
    with pytest.raises(TypeError):
        polynomial_derivative((0.1,), 0)
    with pytest.raises(TypeError):
        ScaleIndex(Fraction(1, 2))
    with pytest.raises(ValueError):
        HorizonIndex(1, -1)
