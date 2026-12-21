"""Checkable receipts for bounded rational expression trees at epsilon -> 0+.

The checker uses only exact Fraction arithmetic; SymPy is used by the issuer,
not by the checker. This module is not a Lean verification of Python.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

__all__ = ["CalculationReceipt", "calculation_receipt", "verify_receipt"]

Poly = tuple[Fraction, ...]
_ZERO = (Fraction(0),)
_ONE = (Fraction(1),)
_BINARY = ("add", "sub", "mul", "div")
_MAX_DEGREE = 64
_MAX_BITS = 256
_MAX_NODES = 128
_MAX_DEPTH = 32
_MAX_STAGES = 64


def _bounded(poly: Poly) -> Poly:
    end = len(poly)
    while end > 1 and not poly[end - 1]:
        end -= 1
    poly = poly[:end]
    if len(poly) > _MAX_DEGREE + 1 or any(
        max(c.numerator.bit_length(), c.denominator.bit_length()) > _MAX_BITS for c in poly
    ):
        raise ValueError("receipt polynomial budget exceeded")
    return poly


def _input_poly(value: tuple) -> Poly:
    if type(value) is not tuple or not 1 <= len(value) <= _MAX_DEGREE + 1:
        raise ValueError("expected a bounded nonempty coefficient tuple")
    if any(type(c) not in (int, Fraction) for c in value):
        raise TypeError("coefficients must be exact int or Fraction")
    for c in value:
        if max(c.numerator.bit_length(), c.denominator.bit_length()) > _MAX_BITS:
            raise ValueError("receipt coefficient budget exceeded")
    return _bounded(tuple(Fraction(c) for c in value))


def _mul(p: Poly, q: Poly) -> Poly:
    if p == _ZERO or q == _ZERO:
        return _ZERO
    if len(p) + len(q) - 2 > 2 * _MAX_DEGREE:
        raise ValueError("receipt multiplication budget exceeded")
    result = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            result[i + j] += a * b
    return tuple(result)


def _add(p: Poly, q: Poly, sign: int) -> Poly:
    return tuple(
        (p[i] if i < len(p) else 0) + sign * (q[i] if i < len(q) else 0)
        for i in range(max(len(p), len(q)))
    )


def _replay(tree: tuple) -> tuple[Poly, Poly, tuple[Poly, ...]]:
    count = 0
    guards: list[Poly] = []

    def visit(node: tuple, depth: int) -> tuple[Poly, Poly]:
        nonlocal count
        count += 1
        if count > _MAX_NODES or depth > _MAX_DEPTH:
            raise ValueError("receipt expression budget exceeded")
        if type(node) is not tuple or not node or type(node[0]) is not str:
            raise TypeError("expected a typed expression tuple")
        tag = node[0]
        if tag == "poly" and len(node) == 2:
            return _input_poly(node[1]), _ONE
        if tag == "neg" and len(node) == 2:
            p, q = visit(node[1], depth + 1)
            return tuple(-c for c in p), q
        if tag not in _BINARY or len(node) != 3:
            raise ValueError("unknown expression operation or wrong arity")
        p, q = visit(node[1], depth + 1)
        r, s = visit(node[2], depth + 1)
        if tag == "div":
            if r == _ZERO:
                raise ZeroDivisionError("identically zero divisor: original domain is empty")
            guards.append(r)
            return _bounded(_mul(p, s)), _bounded(_mul(q, r))
        if tag == "mul":
            return _bounded(_mul(p, r)), _bounded(_mul(q, s))
        return (
            _bounded(_add(_mul(p, s), _mul(r, q), 1 if tag == "add" else -1)),
            _bounded(_mul(q, s)),
        )

    p, q = visit(tree, 0)
    return p, q, tuple(guards)


def _stages(stages: tuple[int, ...]) -> tuple[int, ...]:
    if type(stages) is not tuple or len(stages) > _MAX_STAGES or any(
        type(n) is not int or n <= 0 or n.bit_length() > _MAX_BITS for n in stages
    ):
        raise ValueError("expected up to 64 bounded positive integer stages")
    return tuple(sorted(set(stages)))


def _at(p: Poly, n: int) -> Fraction:
    x = Fraction(1, n)
    value = Fraction(0)
    for c in reversed(p):
        value = value * x + c
    return value


@dataclass(frozen=True, slots=True)
class CalculationReceipt:
    """Evidence for one expression; sample results are not an exhaustive domain list."""

    expression: tuple
    raw_numerator: Poly
    raw_denominator: Poly
    normalized_numerator: Poly
    normalized_denominator: Poly
    domain_guards: tuple[Poly, ...]
    eventual_sign: int
    limit_kind: str
    standard_part: Fraction | None
    samples: tuple[tuple[int, Fraction | None], ...]


def _assemble(
    expression: tuple, raw: tuple[Poly, Poly, tuple[Poly, ...]],
    p: Poly, q: Poly, stages: tuple[int, ...],
) -> CalculationReceipt:
    a, b, guards = raw
    if q == _ZERO or q[-1] != 1 or _mul(a, q) != _mul(p, b):
        raise ValueError("normalized fraction failed the exact identity check")
    if p == _ZERO:
        sign, limit, part = 0, "finite", Fraction(0)
    else:
        i, c = next((i, c) for i, c in enumerate(p) if c)
        j, d = next((j, d) for j, d in enumerate(q) if d)
        ratio = c / d
        sign = 1 if ratio > 0 else -1
        limit = "finite" if i >= j else ("positive_infinity" if sign > 0 else "negative_infinity")
        part = (ratio if i == j else Fraction(0)) if i >= j else None
    samples = tuple(
        (n, None if any(not _at(g, n) for g in guards) else _at(a, n) / _at(b, n))
        for n in stages
    )
    return CalculationReceipt(expression, a, b, p, q, guards, sign, limit, part, samples)


def calculation_receipt(expression: tuple, *, stages: tuple[int, ...] = ()) -> CalculationReceipt:
    """Issue a receipt. Use ('poly', ascending_coefficients), ('neg', x),
    or (operation, x, y) for add/sub/mul/div. Pass explicit division nodes to
    preserve original sample domains. An already simplified expression cannot
    reveal holes that were lost before this call.
    """
    from .infinitesimals import Infinitesimal

    chosen = _stages(stages)
    raw = _replay(expression)
    value = Infinitesimal(raw[0], raw[1])
    return _assemble(
        expression, raw, _input_poly(value.numerator), _input_poly(value.denominator), chosen
    )


def verify_receipt(
    receipt: CalculationReceipt, *, expression: tuple, stages: tuple[int, ...] = (),
) -> bool:
    """Independently recheck claims against the caller's expected tree and stages.

    Checks field identity, not coprimality, issuer identity, or original syntax
    that was not supplied. Verification does not import the symbolic backend.
    """
    if type(receipt) is not CalculationReceipt:
        return False
    try:
        if type(receipt.eventual_sign) is not int or type(receipt.limit_kind) is not str:
            return False
        if receipt.standard_part is not None and type(receipt.standard_part) is not Fraction:
            return False
        chosen = _stages(stages)
        raw = _replay(expression)
        # Validate sizes and exact types before traversing submitted evidence.
        if _replay(receipt.expression) != raw or receipt.expression != expression:
            return False
        for poly in (receipt.raw_numerator, receipt.raw_denominator,
                     receipt.normalized_numerator, receipt.normalized_denominator):
            _input_poly(poly)
            if any(type(c) is not Fraction for c in poly):
                return False
        if type(receipt.domain_guards) is not tuple or len(receipt.domain_guards) != len(raw[2]):
            return False
        for guard in receipt.domain_guards:
            _input_poly(guard)
            if any(type(c) is not Fraction for c in guard):
                return False
        if type(receipt.samples) is not tuple or len(receipt.samples) != len(chosen):
            return False
        for sample in receipt.samples:
            if (type(sample) is not tuple or len(sample) != 2 or type(sample[0]) is not int
                    or (sample[1] is not None and type(sample[1]) is not Fraction)):
                return False
        expected = _assemble(
            expression, raw, _input_poly(receipt.normalized_numerator),
            _input_poly(receipt.normalized_denominator), chosen,
        )
        return receipt == expected
    except (TypeError, ValueError, ZeroDivisionError):
        return False
