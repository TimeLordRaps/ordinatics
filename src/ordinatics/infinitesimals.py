"""An exact ordered rational-function field at a positive infinitesimal.

This is Q(t) at t -> 0+, not a construction of all surreals or hyperreals.
The symbolic extra supplies polynomial normalization; no numeric sampling.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import total_ordering

from sympy import Poly, Symbol

_T = Symbol("t")
Scalar = int | Fraction


def _poly(coefficients: tuple[Scalar, ...]) -> Poly:
    if not isinstance(coefficients, tuple) or not coefficients:
        raise TypeError("expected a nonempty tuple of exact rational coefficients")
    if any(type(x) not in (int, Fraction) for x in coefficients):
        raise TypeError("coefficients must be int or Fraction, not bool or float")
    return Poly.from_list(list(reversed(coefficients)), _T, domain="QQ")


def _coefficients(value: Poly) -> tuple[Fraction, ...]:
    return tuple(Fraction(int(x.p), int(x.q)) for x in reversed(value.all_coeffs()))


def _near_zero_sign(value: Poly) -> int:
    for c in reversed(value.all_coeffs()):
        if c:
            return 1 if c > 0 else -1
    return 0


@total_ordering
@dataclass(frozen=True, slots=True, eq=False)
class Infinitesimal:
    """A reduced rational function with a positive infinitesimal variable."""

    numerator: tuple[Scalar, ...] = (0,)
    denominator: tuple[Scalar, ...] = (1,)

    def __post_init__(self) -> None:
        p, q = self._polynomials()
        if q.is_zero:
            raise ZeroDivisionError("zero polynomial denominator")
        g = p.gcd(q)
        p, q = p.exquo(g), q.exquo(g)
        scale = 1 / q.LC()
        object.__setattr__(self, "numerator", _coefficients(p.mul_ground(scale)))
        object.__setattr__(self, "denominator", _coefficients(q.mul_ground(scale)))

    @classmethod
    def _from_polynomials(cls, p: Poly, q: Poly) -> Infinitesimal:
        return cls(_coefficients(p), _coefficients(q))

    @staticmethod
    def _coerce(other):
        if isinstance(other, Infinitesimal):
            return other
        if type(other) in (int, Fraction):
            return Infinitesimal((other,))
        return NotImplemented

    def _polynomials(self) -> tuple[Poly, Poly]:
        return _poly(self.numerator), _poly(self.denominator)

    def __eq__(self, other):
        other = self._coerce(other)
        if other is NotImplemented:
            return NotImplemented
        return (self.numerator, self.denominator) == (other.numerator, other.denominator)

    def __hash__(self):
        if len(self.numerator) == len(self.denominator) == 1:
            return hash(self.numerator[0] / self.denominator[0])
        return hash((self.numerator, self.denominator))

    def __lt__(self, other):
        other = self._coerce(other)
        if other is NotImplemented:
            return NotImplemented
        p, q = self._polynomials()
        r, s = other._polynomials()
        return _near_zero_sign(p * s - r * q) * _near_zero_sign(q) * _near_zero_sign(s) < 0

    def __add__(self, other):
        other = self._coerce(other)
        if other is NotImplemented:
            return NotImplemented
        p, q = self._polynomials()
        r, s = other._polynomials()
        return self._from_polynomials(p * s + r * q, q * s)

    __radd__ = __add__

    def __neg__(self):
        p, q = self._polynomials()
        return self._from_polynomials(-p, q)

    def __sub__(self, other):
        other = self._coerce(other)
        return NotImplemented if other is NotImplemented else self + (-other)

    def __rsub__(self, other):
        other = self._coerce(other)
        return NotImplemented if other is NotImplemented else other + (-self)

    def __mul__(self, other):
        other = self._coerce(other)
        if other is NotImplemented:
            return NotImplemented
        p, q = self._polynomials()
        r, s = other._polynomials()
        return self._from_polynomials(p * r, q * s)

    __rmul__ = __mul__

    def reciprocal(self):
        p, q = self._polynomials()
        return self._from_polynomials(q, p)

    def __truediv__(self, other):
        other = self._coerce(other)
        return NotImplemented if other is NotImplemented else self * other.reciprocal()

    def __rtruediv__(self, other):
        other = self._coerce(other)
        return NotImplemented if other is NotImplemented else other * self.reciprocal()

    def __pow__(self, exponent):
        if type(exponent) is not int:
            return NotImplemented
        if abs(exponent) > 1024:
            raise ValueError("power exceeds the supported exponent bound")
        p, q = self._polynomials()
        if exponent < 0:
            p, q, exponent = q, p, -exponent
        return self._from_polynomials(p**exponent, q**exponent)


EPSILON = Infinitesimal((0, 1))
