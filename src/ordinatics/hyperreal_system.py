"""One typed interface to the executable rational-germ hyperreal fragment.

If U is any nonprincipal ultrafilter on the natural numbers, evaluation at
t=1/n embeds Q(t) as an ordered subfield of the corresponding real ultrapower.
Rational signs and equalities stabilize, so this module never queries U.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import comb
from typing import ClassVar

from .infinitesimals import EPSILON, Infinitesimal, Scalar
from .recursive_ordinals import OMEGA, RecursiveOrdinal, epsilon

H = 1 / EPSILON
MAX_POLYNOMIAL_DEGREE = 24


def _rational(value: Scalar) -> Fraction:
    if type(value) not in (int, Fraction):
        raise TypeError("expected an exact int or Fraction")
    return Fraction(value)


def _polynomial(coefficients: tuple[Scalar, ...]) -> tuple[Fraction, ...]:
    if type(coefficients) is not tuple or not coefficients:
        raise TypeError("expected nonempty ascending polynomial coefficients")
    if len(coefficients) > MAX_POLYNOMIAL_DEGREE + 1:
        raise ValueError("polynomial degree exceeds the supported bound")
    return tuple(_rational(x) for x in coefficients)


def _evaluate(coefficients: tuple[Fraction, ...], x: Fraction | Infinitesimal):
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


def sample(germ: Infinitesimal, n: int) -> Fraction:
    """Evaluate the representative at t=1/n, rejecting a pole at that step."""
    if not isinstance(germ, Infinitesimal) or type(n) is not int or n <= 0:
        raise TypeError("expected a germ and a positive integer stage")
    x = Fraction(1, n)
    return _evaluate(germ.numerator, x) / _evaluate(germ.denominator, x)


@dataclass(frozen=True, slots=True)
class OrdinalIndex:
    """A hierarchy selector; never an input to hyperreal arithmetic."""

    kind: ClassVar[str] = "ordinal_hierarchy"
    level: int
    index: RecursiveOrdinal

    def __post_init__(self) -> None:
        if type(self.level) is not int or not isinstance(self.index, RecursiveOrdinal):
            raise TypeError("expected an integer level and an ordinal index")
        if self.level not in (0, 1):
            raise ValueError("this executable adapter supports Veblen levels 0 and 1 only")

    def resolve(self) -> RecursiveOrdinal:
        return OMEGA ** self.index if self.level == 0 else epsilon(self.index)


@dataclass(frozen=True, slots=True)
class ScaleIndex:
    """The exact rational-germ monomial t**power, with integer power."""

    kind: ClassVar[str] = "rational_germ_scale"
    power: int

    def __post_init__(self) -> None:
        if type(self.power) is not int:
            raise TypeError("this fragment accepts integer scale powers only")
        if abs(self.power) > 1024:
            raise ValueError("scale power exceeds the supported bound")

    def resolve(self) -> Infinitesimal:
        return EPSILON ** self.power


def leading_term(germ: Infinitesimal) -> tuple[Fraction, ScaleIndex] | None:
    """Return coefficient and scale of the first nonzero term at 0+."""
    if not isinstance(germ, Infinitesimal):
        raise TypeError("leading term requires a rational germ")
    if germ == 0:
        return None
    i, numerator = next((i, c) for i, c in enumerate(germ.numerator) if c)
    j, denominator = next((j, c) for j, c in enumerate(germ.denominator) if c)
    return numerator / denominator, ScaleIndex(i - j)

@dataclass(frozen=True, slots=True)
class HorizonIndex:
    """An eventually positive integer mesh size represented by a*n+b."""

    kind: ClassVar[str] = "affine_hypernatural"
    slope: int = 1
    offset: int = 0

    def __post_init__(self) -> None:
        if type(self.slope) is not int or type(self.offset) is not int:
            raise TypeError("horizon coefficients must be exact integers")
        if self.slope < 1 or self.slope + self.offset < 1:
            raise ValueError("mesh size must be positive from stage 1 and grow")

    def resolve(self) -> Infinitesimal:
        return self.slope * H + self.offset


@dataclass(frozen=True, slots=True)
class IndexFrame:
    """Typed calculation metadata. Presence implies no mathematical bridge."""

    ordinal: OrdinalIndex | None = None
    scale: ScaleIndex | None = None
    horizon: HorizonIndex | None = None

    def __post_init__(self) -> None:
        for value, cls in [
            (self.ordinal, OrdinalIndex), (self.scale, ScaleIndex), (self.horizon, HorizonIndex)
        ]:
            if value is not None and type(value) is not cls:
                raise TypeError(f"frame slot requires {cls.__name__}")


@dataclass(frozen=True, slots=True)
class StandardPart:
    exact: Infinitesimal
    value: Fraction
    remainder: Infinitesimal

    @property
    def remainder_leading_term(self) -> tuple[Fraction, ScaleIndex] | None:
        return leading_term(self.remainder)


def standard_part(germ: Infinitesimal) -> StandardPart:
    """Return the exact finite limit at 0+, rejecting an unbounded pole."""
    if not isinstance(germ, Infinitesimal):
        raise TypeError("standard part requires a rational germ")
    if germ == 0:
        return StandardPart(germ, Fraction(0), germ)
    i, num = next((i, c) for i, c in enumerate(germ.numerator) if c)
    j, den = next((j, c) for j, c in enumerate(germ.denominator) if c)
    if i < j:
        raise ValueError("unbounded germ has no finite standard part")
    value = Fraction(0) if i > j else num / den
    return StandardPart(germ, value, germ - value)


@dataclass(frozen=True, slots=True)
class Derivative:
    left: StandardPart
    right: StandardPart
    value: Fraction | None
    frame: IndexFrame


@dataclass(frozen=True, slots=True)
class Integral:
    mesh_size: Infinitesimal
    right_sum: StandardPart
    frame: IndexFrame


def two_sided_limit(
    left: Infinitesimal, right: Infinitesimal, *, frame: IndexFrame = IndexFrame(),
) -> Derivative:
    """Compare supplied left/right quotients as t -> 0+, not arbitrary callables."""
    if type(frame) is not IndexFrame:
        raise TypeError("expected an IndexFrame")
    a, b = standard_part(left), standard_part(right)
    return Derivative(a, b, a.value if a.value == b.value else None, frame)


def polynomial_derivative(
    coefficients: tuple[Scalar, ...], at: Scalar, *, frame: IndexFrame = IndexFrame(),
) -> Derivative:
    """Evaluate both difference quotients with the signed steps -t and +t."""
    p, x = _polynomial(coefficients), _rational(at)
    base = _evaluate(p, x)
    left = (_evaluate(p, x - EPSILON) - base) / -EPSILON
    right = (_evaluate(p, x + EPSILON) - base) / EPSILON
    return two_sided_limit(left, right, frame=frame)


def polynomial_right_sum(
    coefficients: tuple[Scalar, ...], *, frame: IndexFrame = IndexFrame(),
) -> Integral:
    """Exact right-endpoint sum of a rational polynomial on [0, 1]."""
    if type(frame) is not IndexFrame:
        raise TypeError("expected an IndexFrame")
    p = _polynomial(coefficients)
    n = (frame.horizon or HorizonIndex()).resolve()
    counts = [n]
    mesh = 1 / n
    mesh_power = mesh
    total = p[0] * n * mesh
    for power in range(1, len(p)):
        # Telescope (j+1)**(power+1) - j**(power+1) on j=1,...,n.
        lower = sum(comb(power + 1, k) * counts[k] for k in range(power))
        counts.append(((n + 1) ** (power + 1) - 1 - lower) / (power + 1))
        mesh_power = mesh_power * mesh
        if p[power]:
            total = total + p[power] * counts[power] * mesh_power
    return Integral(mesh, standard_part(total), frame)
