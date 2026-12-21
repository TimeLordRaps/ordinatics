"""Experimental recursive Cantor normal form with indexed epsilon atoms."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import total_ordering
from types import NotImplementedType

from .ordinals import Ordinal, _nonnegative_index

MAX_CNF_DEPTH = 64
MAX_LEGACY_DEGREE = 100_000
MAX_INFINITE_BASE_TAIL = 1024


@total_ordering
@dataclass(frozen=True, slots=True)
class RecursiveOrdinal:
    """Exact canonical terms (ordinal exponent, positive int), largest first.

    Fixed-point atoms accept legacy ordinal indices strictly below omega ** omega.
    The notation is bounded in nesting and does not represent the index ceiling.
    """

    terms: tuple[tuple[RecursiveOrdinal, int], ...] = ()
    epsilon_index: Ordinal | None = field(default=None, kw_only=True)
    depth: int = field(init=False, compare=False, repr=False)
    _max_epsilon_index: Ordinal | None = field(init=False, compare=False, repr=False)

    def __post_init__(self) -> None:
        if type(self.terms) is not tuple:
            raise TypeError("terms must be a tuple")
        if self.epsilon_index is not None:
            if type(self.epsilon_index) is not Ordinal:
                raise TypeError("epsilon_index must be a legacy Ordinal")
            if self.terms:
                raise ValueError("an epsilon atom cannot carry explicit terms")
            object.__setattr__(self, "depth", 1)
            object.__setattr__(self, "_max_epsilon_index", self.epsilon_index)
            return
        previous = None
        depth = 0
        max_index = None
        for term in self.terms:
            if type(term) is not tuple or len(term) != 2:
                raise TypeError("each term must be an (exponent, coefficient) tuple")
            exponent, coefficient = term
            if type(exponent) is not RecursiveOrdinal or type(coefficient) is not int:
                raise TypeError("expected a RecursiveOrdinal exponent and an int coefficient")
            if coefficient <= 0 or (previous is not None and not previous > exponent):
                raise ValueError("use positive coefficients and strictly descending exponents")
            previous = exponent
            index = exponent._max_epsilon_index
            if index is not None and (max_index is None or max_index < index):
                max_index = index
            depth = max(depth, exponent.depth + 1)
        # Collapse omega**epsilon(index) to that same canonical atom.
        if len(self.terms) == 1:
            exponent, coefficient = self.terms[0]
            if coefficient == 1 and exponent.epsilon_index is not None:
                object.__setattr__(self, "terms", ())
                object.__setattr__(self, "epsilon_index", exponent.epsilon_index)
                depth = 1
        if depth > MAX_CNF_DEPTH:
            raise ValueError(f"recursive CNF depth exceeds {MAX_CNF_DEPTH}")
        object.__setattr__(self, "depth", depth)
        object.__setattr__(self, "_max_epsilon_index", max_index)

    @property
    def cnf_terms(self) -> tuple[tuple[RecursiveOrdinal, int], ...]:
        """Expose one CNF layer without recursively expanding fixed-point atoms."""
        return ((self, 1),) if self.epsilon_index is not None else self.terms

    @classmethod
    def from_int(cls, value: object) -> RecursiveOrdinal:
        """Construct a finite ordinal."""
        n = _nonnegative_index(value, "value")
        return cls(((ZERO, n),)) if n else ZERO

    @classmethod
    def omega_power(cls, exponent: RecursiveOrdinal) -> RecursiveOrdinal:
        """Return omega to the given ordinal power."""
        return cls(((exponent, 1),))

    @classmethod
    def from_legacy(cls, value: Ordinal) -> RecursiveOrdinal:
        """Widen a legacy ordinal without changing its value."""
        if not isinstance(value, Ordinal):
            raise TypeError("expected a legacy Ordinal")
        return cls(tuple(
            (cls.from_int(i), value.coefficients[i])
            for i in range(len(value.coefficients) - 1, -1, -1)
            if value.coefficients[i]
        ))

    def to_int(self) -> int:
        """Return a natural number, rejecting infinite values."""
        if not self.cnf_terms:
            return 0
        exponent, coefficient = self.cnf_terms[0]
        if exponent.cnf_terms:
            raise ValueError("not a finite ordinal")
        return coefficient

    def to_legacy(self) -> Ordinal:
        """Narrow losslessly, with an allocation bound for dense coefficients."""
        if self >= OMEGA_OMEGA:
            raise ValueError("outside the legacy domain below omega ** omega")
        if not self.cnf_terms:
            return Ordinal()
        degree = self.cnf_terms[0][0].to_int()
        if degree > MAX_LEGACY_DEGREE:
            raise ValueError("legacy coefficient allocation exceeds the supported degree")
        coefficients = [0] * (degree + 1)
        for exponent, coefficient in self.cnf_terms:
            coefficients[exponent.to_int()] = coefficient
        return Ordinal(tuple(coefficients))

    def __lt__(self, other: object) -> bool | NotImplementedType:
        if not isinstance(other, RecursiveOrdinal):
            return NotImplemented
        # In a non-atom normal form the largest atom index determines
        # which fixed-point interval contains it. Never unfold atom CNFs here.
        left, right = self.epsilon_index, other.epsilon_index
        if left is not None and right is not None:
            return left < right
        if left is not None:
            ceiling = other._max_epsilon_index
            return ceiling is not None and left <= ceiling
        if right is not None:
            ceiling = self._max_epsilon_index
            return ceiling is None or ceiling < right
        return self.terms < other.terms

    def __add__(self, other: object) -> RecursiveOrdinal | NotImplementedType:
        if not isinstance(other, RecursiveOrdinal):
            return NotImplemented
        if not other.cnf_terms:
            return self
        lead, coeff = other.cnf_terms[0]
        keep = []
        for exp, count in self.cnf_terms:
            if exp < lead:
                break
            if exp == lead:
                return RecursiveOrdinal((*keep, (exp, count + coeff), *other.cnf_terms[1:]))
            keep.append((exp, count))
        return RecursiveOrdinal((*keep, *other.cnf_terms))

    def __mul__(self, other: object) -> RecursiveOrdinal | NotImplementedType:
        if not isinstance(other, RecursiveOrdinal):
            return NotImplemented
        if not self.cnf_terms or not other.cnf_terms:
            return ZERO
        lead, coefficient = self.cnf_terms[0]
        terms = []
        for exp, count in other.cnf_terms:
            if exp.cnf_terms:
                terms.append((lead + exp, count))
            else:
                terms.extend(((lead, coefficient * count), *self.cnf_terms[1:]))
        return RecursiveOrdinal(tuple(terms))

    @property
    def is_limit(self) -> bool:
        """Whether this is nonzero and has no immediate predecessor."""
        return bool(self.cnf_terms and self.cnf_terms[-1][0].cnf_terms)

    def predecessor(self) -> RecursiveOrdinal:
        """Return the predecessor of a successor, rejecting zero and limits."""
        if not self.cnf_terms or self.is_limit:
            raise ValueError("only a successor has a predecessor")
        exponent, coefficient = self.cnf_terms[-1]
        if coefficient == 1:
            return RecursiveOrdinal(self.cnf_terms[:-1])
        return RecursiveOrdinal((*self.cnf_terms[:-1], (exponent, coefficient - 1)))

    def fundamental_sequence(self, index: object) -> RecursiveOrdinal:
        """Use the n+1 convention: omega[0] = 1 and omega[1] = 2."""
        n = _nonnegative_index(index, "index")
        if not self.is_limit:
            raise ValueError("a fundamental sequence requires a nonzero limit")
        if self.epsilon_index is not None:
            index = self.epsilon_index
            if index.is_limit:
                # The fixed-point enumeration is continuous at a limit index.
                return epsilon(index.fundamental_sequence(n))
            value = epsilon(index.predecessor) + ONE if index.is_successor else OMEGA
            for _ in range(n):
                value = self.omega_power(value)
            return value
        exponent, coefficient = self.cnf_terms[-1]
        prefix = self.cnf_terms[:-1]
        if coefficient > 1:
            prefix = (*prefix, (exponent, coefficient - 1))
        if exponent.epsilon_index is not None:
            return RecursiveOrdinal(prefix) + exponent.fundamental_sequence(n)
        if exponent.is_limit:
            return RecursiveOrdinal((*prefix, (exponent.fundamental_sequence(n), 1)))
        return RecursiveOrdinal((*prefix, (exponent.predecessor(), n + 1)))

    def __pow__(self, exponent: object) -> RecursiveOrdinal | NotImplementedType:
        """Compute ordinal powers within the recursive CNF representation bounds."""
        if not isinstance(exponent, RecursiveOrdinal):
            return NotImplemented
        if not exponent.cnf_terms:
            return ONE
        if exponent == ONE or self in (ZERO, ONE):
            return self
        lead, coefficient = self.cnf_terms[0]
        if lead.cnf_terms and len(self.cnf_terms) == 1 and coefficient == 1:
            return self.omega_power(lead * exponent)

        infinite_terms = exponent.cnf_terms
        tail = 0
        if not infinite_terms[-1][0].cnf_terms:
            tail = infinite_terms[-1][1]
            infinite_terms = infinite_terms[:-1]

        if lead.cnf_terms:
            # For infinite a and nonzero limit L, a**L = omega**(lead(a)*L).
            # Then a**(L+n) = a**L * a**n, in precisely this order.
            if tail > MAX_INFINITE_BASE_TAIL:
                raise ValueError("infinite base has an oversized finite exponent tail")
            limit = RecursiveOrdinal(infinite_terms)
            prefix = self.omega_power(lead * limit) if infinite_terms else ONE
            power = self
            finite_power = ONE
            while tail:
                if tail & 1:
                    finite_power = finite_power * power
                tail >>= 1
                if tail:
                    power = power * power
            return prefix * finite_power

        # A finite a >= 2 instead uses a**(omega*d+n) = omega**d * a**n.
        quotient_terms = []
        for power, count in infinite_terms:
            if power.cnf_terms[0][0].cnf_terms:
                reduced = power  # 1 + beta = beta for an infinite beta.
            else:
                reduced = self.from_int(power.to_int() - 1)
            quotient_terms.append((reduced, count))
        if tail * coefficient.bit_length() > 1_000_000:
            raise ValueError("finite power exceeds the coefficient budget")
        return RecursiveOrdinal(
            ((RecursiveOrdinal(tuple(quotient_terms)), coefficient**tail),)
        )


ZERO = RecursiveOrdinal()
ONE = RecursiveOrdinal(((ZERO, 1),))
OMEGA = RecursiveOrdinal.omega_power(ONE)
OMEGA_OMEGA = RecursiveOrdinal.omega_power(OMEGA)



def epsilon(index: object) -> RecursiveOrdinal:
    """Return the indexed fixed point, accepting ordinals below omega ** omega."""
    if isinstance(index, RecursiveOrdinal):
        index = index.to_legacy()
    if type(index) is not Ordinal:
        index = Ordinal.from_int(index)
    return RecursiveOrdinal(epsilon_index=index)


EPSILON_ZERO = epsilon(0)
EPSILON_ONE = epsilon(1)
EPSILON_OMEGA = epsilon(OMEGA)
