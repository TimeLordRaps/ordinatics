"""Regressions for finite-prefix and symbolic-denotation audit failures."""

from __future__ import annotations

import pytest

from ordinatics.calculus import VeblenTerm, _sequence_limit
from ordinatics.dynamics import (
    LimitRuleEvaluationError,
    OrdinalDynamicalSystem,
    UnspecifiedLimitRuleError,
)
from ordinatics.ordinals import OMEGA, Ordinal


def test_failed_limit_rule_remains_unknown() -> None:
    def failing_limit(_trajectory: list[Ordinal]) -> Ordinal:
        raise RuntimeError("deliberate limit failure")

    system = OrdinalDynamicalSystem(lambda value: value + 1, limit_rule=failing_limit)

    with pytest.raises(LimitRuleEvaluationError, match="convergence is UNKNOWN"):
        system.orbit(0, max_stage=OMEGA)


def test_transfinite_orbit_requires_declared_limit_semantics() -> None:
    system = OrdinalDynamicalSystem(lambda value: value + 1)

    with pytest.raises(UnspecifiedLimitRuleError, match="remains UNKNOWN"):
        system.orbit(0, max_stage=OMEGA)


def test_finite_prefix_does_not_authorize_limit_attractor() -> None:
    def capped(value: Ordinal) -> Ordinal:
        if value.is_finite:
            return Ordinal.from_int(min(value.to_int() + 1, 1000))
        return value

    system = OrdinalDynamicalSystem(capped, limit_rule=_sequence_limit)

    with pytest.raises(ValueError, match="finite prefix does not certify"):
        system.find_attractor(0, max_steps=50)


def test_nested_veblen_syntax_with_same_denotation_has_same_hash() -> None:
    direct = VeblenTerm(0, 1)
    nested = VeblenTerm(0, VeblenTerm(0, 0))

    assert direct.eval() == nested.eval() == OMEGA
    assert direct == nested
    assert hash(direct) == hash(nested)
