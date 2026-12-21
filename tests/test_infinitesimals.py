from fractions import Fraction

import pytest

from ordinatics.infinitesimals import EPSILON, Infinitesimal
from ordinatics.recursive_ordinals import OMEGA


def test_positive_infinitesimal_and_infinite_reciprocal():
    t = EPSILON
    assert 0 < t**2 < t < 2 * t
    for n in [1, 2, 10, 10**100]:
        assert t < Fraction(1, n)
        assert 1 / t > n
    assert (1 / t) * t == 1
    assert t**-2 * t**2 == 1


def test_exact_cancellation_and_hashed_constants():
    t = EPSILON
    assert (t + t**2) / t == 1 + t
    assert Infinitesimal((0, 2), (0, 4)) == Fraction(1, 2)
    assert hash(Infinitesimal((0, 2), (0, 4))) == hash(Fraction(1, 2))
    assert t - t == 0
    assert 1 - t < 1 < 1 + t


def test_denominator_sign_at_zero_is_not_high_degree_sign():
    t = EPSILON
    assert 1 / (t - 1) < -1 < 1 / (t + 1) < 1
    assert 1 / (t**2 - t) < -(1 / t)


def test_refuse_mixed_ordinal_inexact_and_zero_denominator():
    with pytest.raises(TypeError):
        EPSILON + OMEGA
    with pytest.raises(TypeError):
        Infinitesimal((0.1,))
    with pytest.raises(TypeError):
        Infinitesimal((True,))
    with pytest.raises(ZeroDivisionError):
        Infinitesimal((1,), (0, 0))
    with pytest.raises(ZeroDivisionError):
        1 / (EPSILON - EPSILON)
