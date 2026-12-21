"""Exact ordinal arithmetic and explicitly bounded semantic tools.

Ordinary ordinal operations, commutative value operations, and bounded
satisfaction are distinct APIs. See the paper and docs for their contracts.
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

__version__ = "0.4.0"

_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    # ordinals
    "OMEGA": ("ordinatics.ordinals", "OMEGA"),
    "ONE": ("ordinatics.ordinals", "ONE"),
    "ZERO": ("ordinatics.ordinals", "ZERO"),
    "Ordinal": ("ordinatics.ordinals", "Ordinal"),
    # algebra
    "X": ("ordinatics.algebra", "X"),
    "PoleError": ("ordinatics.algebra", "PoleError"),
    "complex_period": ("ordinatics.algebra", "complex_period"),
    "rational_function": ("ordinatics.algebra", "rational_function"),
    "rational_power_image": ("ordinatics.algebra", "rational_power_image"),
    "specialize": ("ordinatics.algebra", "specialize"),
    "wrap": ("ordinatics.algebra", "wrap"),
    # fundamental sequences and Hardy hierarchy
    "HardyBudgetError": ("ordinatics.fundamental", "HardyBudgetError"),
    "HardyDescent": ("ordinatics.fundamental", "HardyDescent"),
    "hardy": ("ordinatics.fundamental", "hardy"),
    "hardy_descent": ("ordinatics.fundamental", "hardy_descent"),
    "hardy_fundamental": ("ordinatics.fundamental", "hardy_fundamental"),
    "hardy_omega_omega": ("ordinatics.fundamental", "hardy_omega_omega"),
    "omega_omega_fundamental": ("ordinatics.fundamental", "omega_omega_fundamental"),
    # evidence-bound Hypermath grounding (optional verification dependency)
    "GroundingError": ("ordinatics.grounding", "GroundingError"),
    "GroundingEvidenceError": ("ordinatics.grounding", "GroundingEvidenceError"),
    "GroundingNotEstablishedError": (
        "ordinatics.grounding",
        "GroundingNotEstablishedError",
    ),
    "GroundingResult": ("ordinatics.grounding", "GroundingResult"),
    "verify_grounding": ("ordinatics.grounding", "verify_grounding"),
    # semantics
    "Add": ("ordinatics.semantics", "Add"),
    "And": ("ordinatics.semantics", "And"),
    "Eq": ("ordinatics.semantics", "Eq"),
    "EvaluationLimitError": ("ordinatics.semantics", "EvaluationLimitError"),
    "Exists": ("ordinatics.semantics", "Exists"),
    "ForAll": ("ordinatics.semantics", "ForAll"),
    "Formula": ("ordinatics.semantics", "Formula"),
    "FreeVariableError": ("ordinatics.semantics", "FreeVariableError"),
    "LanguageMembershipError": ("ordinatics.semantics", "LanguageMembershipError"),
    "Implies": ("ordinatics.semantics", "Implies"),
    "Le": ("ordinatics.semantics", "Le"),
    "Lt": ("ordinatics.semantics", "Lt"),
    "MalformedSyntaxError": ("ordinatics.semantics", "MalformedSyntaxError"),
    "Mul": ("ordinatics.semantics", "Mul"),
    "Nat": ("ordinatics.semantics", "Nat"),
    "Ne": ("ordinatics.semantics", "Ne"),
    "Not": ("ordinatics.semantics", "Not"),
    "Or": ("ordinatics.semantics", "Or"),
    "OrdinaticsSemanticsError": ("ordinatics.semantics", "OrdinaticsSemanticsError"),
    "Term": ("ordinatics.semantics", "Term"),
    "Truth": ("ordinatics.semantics", "Truth"),
    "Var": ("ordinatics.semantics", "Var"),
    "evaluate": ("ordinatics.semantics", "evaluate"),
    "free_variables": ("ordinatics.semantics", "free_variables"),
    "rank": ("ordinatics.semantics", "rank"),
    "substitute": ("ordinatics.semantics", "substitute"),
    # calculus
    "Delta": ("ordinatics.calculus", "Delta"),
    "DifferenceOperator": ("ordinatics.calculus", "DifferenceOperator"),
    "DomainError": ("ordinatics.calculus", "DomainError"),
    "NormalFunction": ("ordinatics.calculus", "NormalFunction"),
    "OrdinalDerivative": ("ordinatics.calculus", "OrdinalDerivative"),
    "VeblenHierarchy": ("ordinatics.calculus", "VeblenHierarchy"),
    "VeblenTerm": ("ordinatics.calculus", "VeblenTerm"),
    "delta": ("ordinatics.calculus", "delta"),
    "derivative": ("ordinatics.calculus", "derivative"),
    "least_fixed_point": ("ordinatics.calculus", "least_fixed_point"),
    "ordinal_supremum": ("ordinatics.calculus", "ordinal_supremum"),
    "veblen": ("ordinatics.calculus", "veblen"),
    # dynamics
    "OrdinalAttractor": ("ordinatics.dynamics", "OrdinalAttractor"),
    "OrdinalDynamicalSystem": ("ordinatics.dynamics", "OrdinalDynamicalSystem"),
    "OrdinalOrbit": ("ordinatics.dynamics", "OrdinalOrbit"),
    "OrdinalTransformation": ("ordinatics.dynamics", "OrdinalTransformation"),
    "find_attractor": ("ordinatics.dynamics", "find_attractor"),
    "find_fixed_point": ("ordinatics.dynamics", "find_fixed_point"),
    "orbit": ("ordinatics.dynamics", "orbit"),
}

__all__ = list(_LAZY_EXPORTS)


def __getattr__(name: str) -> Any:
    target = _LAZY_EXPORTS.get(name)
    if target is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module_name, attribute_name = target
    value = getattr(import_module(module_name), attribute_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))

