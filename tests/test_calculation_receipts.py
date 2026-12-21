from dataclasses import replace
from fractions import Fraction as Q

import pytest

from ordinatics.calculation_receipts import calculation_receipt, verify_receipt

ONE = ("poly", (1,))
T = ("poly", (0, 1))
HOLE = ("poly", (1, -1))
NESTED = ("div", ONE, ("div", ONE, HOLE))


@pytest.mark.parametrize(
    "expr,p,q,sign,limit,part,samples",
    [
        (("div", HOLE, HOLE), (1,), (1,), 1, "finite", Q(1), (None, Q(1), Q(1))),
        (NESTED, (1, -1), (1,), 1, "finite", Q(1), (None, Q(1, 2), Q(10, 11))),
        (HOLE, (1, -1), (1,), 1, "finite", Q(1), (Q(0), Q(1, 2), Q(10, 11))),
        (("mul", ("poly", (0,)), NESTED), (0,), (1,), 0, "finite", Q(0), (None, Q(0), Q(0))),
        (T, (0, 1), (1,), 1, "finite", Q(0), (Q(1), Q(1, 2), Q(1, 11))),
        (("div", ONE, T), (1,), (0, 1), 1, "positive_infinity", None, (Q(1), Q(2), Q(11))),
        (("neg", ("div", ONE, T)), (-1,), (0, 1), -1, "negative_infinity", None, (-Q(1), -Q(2), -Q(11))),
        (("div", ONE, ("poly", (-2, 1))), (1,), (-2, 1), -1, "finite", -Q(1, 2), (-Q(1), -Q(2, 3), -Q(11, 21))),
        (("poly", (1, -101)), (1, -101), (1,), 1, "finite", Q(1), (-Q(100), -Q(99, 2), -Q(90, 11))),
    ],
)
def test_checked_claims(expr, p, q, sign, limit, part, samples):
    receipt = calculation_receipt(expr, stages=(11, 2, 1, 2))
    assert (receipt.normalized_numerator, receipt.normalized_denominator) == (p, q)
    assert (receipt.eventual_sign, receipt.limit_kind, receipt.standard_part) == (sign, limit, part)
    assert receipt.samples == tuple(zip((1, 2, 11), samples))
    assert verify_receipt(receipt, expression=expr, stages=(1, 2, 11))


@pytest.mark.parametrize(
    "edits",
    [
        {"domain_guards": ()},
        {"normalized_numerator": (Q(2), Q(-1))},
        {"normalized_numerator": (Q(1), Q(-1), Q(0))},
        {"normalized_denominator": (Q(0),)},
        {"raw_denominator": (1,)},
        {"standard_part": 1.0},
        {"eventual_sign": True},
        {"samples": ((1, Q(0)), (2, Q(1, 2)))},
        {"limit_kind": "negative_infinity"},
        {"expression": HOLE},
    ],
)
def test_forged_claim_rejected(edits):
    stages = (1, 2)
    receipt = calculation_receipt(NESTED, stages=stages)
    assert not verify_receipt(replace(receipt, **edits), expression=NESTED, stages=stages)


def test_caller_controls_identity_and_sample_coverage():
    r = calculation_receipt(NESTED, stages=(1, 2))
    assert not verify_receipt(r, expression=HOLE, stages=(1, 2))
    assert not verify_receipt(r, expression=NESTED, stages=(1, 2, 3))
    assert not verify_receipt(r, expression=NESTED, stages=(2,))


@pytest.mark.parametrize(
    "expr,error",
    [
        ("1/(1-x)", TypeError),
        (("poly", (0.5,)), TypeError),
        (("poly", (True,)), TypeError),
        (("poly", (1 << 256,)), ValueError),
        (("mul", ("poly", (0,) * 64 + (1,)), T), ValueError),
        (("div", ONE, ("sub", T, T)), ZeroDivisionError),
        (("mul", ("poly", (0,)), ("div", ONE, ("poly", (0,)))), ZeroDivisionError),
        (("pow", ONE, T), ValueError),
    ],
)
def test_invalid_or_over_budget(expr, error):
    with pytest.raises(error):
        calculation_receipt(expr)


def test_depth_and_stage_budget():
    expr = ONE
    for _ in range(34):
        expr = ("neg", expr)
    with pytest.raises(ValueError):
        calculation_receipt(expr)
    for stages in [(0,), (True,), (1 << 256,), tuple(range(1, 66))]:
        with pytest.raises(ValueError):
            calculation_receipt(ONE, stages=stages)


def test_checker_does_not_reissue_or_use_sympy(monkeypatch):
    import builtins

    r = calculation_receipt(NESTED, stages=(1,))
    original = builtins.__import__

    def guard(name, *args, **kwargs):
        assert name != "infinitesimals" and not name.startswith("sympy")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guard)
    assert verify_receipt(r, expression=NESTED, stages=(1,))


def test_calculus_receipts_against_existing_runtime():
    from ordinatics.hyperreal_system import (
        HorizonIndex,
        IndexFrame,
        polynomial_derivative,
        polynomial_right_sum,
        sample,
    )

    stages = (1, 2, 11)
    # f(x) = x^2 at x = 3. Keep the literal signed quotient in each tree.
    for h, observed in (
        (("neg", T), polynomial_derivative((0, 0, 1), 3).left),
        (T, polynomial_derivative((0, 0, 1), 3).right),
    ):
        xh = ("add", ("poly", (3,)), h)
        expr = ("div", ("sub", ("mul", xh, xh), ("poly", (9,))), h)
        r = calculation_receipt(expr, stages=stages)
        assert verify_receipt(r, expression=expr, stages=stages)
        assert r.standard_part == observed.value == 6
        assert r.samples == tuple((n, sample(observed.exact, n)) for n in stages)

    # Right sum for x with N = 2/epsilon + 1: 1/2 + 1/(2N).
    frame = IndexFrame(horizon=HorizonIndex(2, 1))
    integral = polynomial_right_sum((0, 1), frame=frame)
    count = ("add", ("div", ("poly", (2,)), T), ONE)
    expr = ("add", ("poly", (Q(1, 2),)), ("div", ONE, ("mul", ("poly", (2,)), count)))
    r = calculation_receipt(expr, stages=stages)
    assert verify_receipt(r, expression=expr, stages=stages)
    assert r.standard_part == integral.right_sum.value == Q(1, 2)
    for n, value in r.samples:
        grid_size = 2 * n + 1
        assert sample(integral.mesh_size, n) == Q(1, grid_size)
        assert value == sample(integral.right_sum.exact, n)
        assert value == sum(Q(k, grid_size**2) for k in range(1, grid_size + 1))
