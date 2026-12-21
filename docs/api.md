# Public Python interface

All names below can be imported directly from `ordinatics`. Source docstrings specify exact parameter and error behavior.

## Ordinals

- `Ordinal(coefficients=())`: canonical immutable coefficients in ascending exponent order, with nonnegative exact integer entries.
- `Ordinal.from_int(n)`: finite ordinal.
- `Ordinal.omega_power(n)`: omega raised to a finite nonnegative integer.
- `ZERO`, `ONE`, `OMEGA`: canonical constants.
- `a + b`, `a * b`, `a ** n`: ordinary ordinal arithmetic. Exact finite integers can be operands.
- `a.natural_add(b)`, `a.natural_mul(b)`: commutative polynomial operations.
- `a.is_finite`, `a.to_int()`: inspect or extract finite ordinals; infinite extraction raises `ValueError`.
- `a.to_sympy(symbol=None)`, `Ordinal.from_sympy(expr, symbol=None)`: exact polynomial representation. The symbol must be a commutative SymPy symbol; the default is `X`.
- Ordinals support comparison, hashing, and readable string output. Finite ordinals compare equal to corresponding exact integers and share their hashes.

Additional ordinal operations:

- **divmod(a, b)** and **a.divmod(b)** give a left quotient and remainder:
  a = b*q + r with r < b. Zero divisor raises ValueError.
- **a.natural_pow(n)** takes a finite nonnegative exponent and iterates
  natural multiplication. The zero power is one.

## Fundamental sequences and Hardy hierarchy

Lazily exported from `ordinatics.fundamental`; standard library only. Every call that runs a descent takes `max_steps` (default 1,000,000).

- `hardy_fundamental(alpha, n)`: `alpha[n]` for a limit `alpha` below `omega**omega` (index is the Hardy argument; `hardy_fundamental(a, n) == a.fundamental_sequence(n - 1)` for `n >= 1`).
- `omega_omega_fundamental(n)`: `omega**omega[n] = omega**n`.
- `hardy(alpha, n, *, max_steps=...)`: `H_alpha(n)` as an exact integer.
- `hardy_descent(alpha, n, *, max_steps=...)`: a `HardyDescent(value, steps, limit_steps)`.
- `hardy_omega_omega(n, *, max_steps=...)`: the descent for `H_(omega**omega)(n) = H_(omega**n)(n)`.
- `HardyBudgetError`: the budget ran out; no value has been established.

See [exponent axis, rank order and Hardy descent](exponent_axis_and_rank_order.md).

## Value algebra

- `X`: a commutative SymPy symbol.
- `rational_function(expr, *, symbol=X)`: validate and cancel an exact rational function over the rationals.
- `specialize(expr, *, symbol=X, at=...)`: evaluate at an exact rational point.
- `wrap(expr, *, symbol=X)`: specialize at minus one-half.
- `PoleError`: a reduced denominator vanishes at the evaluation point.
- `rational_power_image(r)`: the exact expression `exp(r*(-log(2) + I*pi))` for rational `r`.
- `complex_period()`: exact `2*pi*I/(-log(2) + I*pi)`.

Pass an ordinal through `.to_sympy()` explicitly to enter this algebra. Foreign symbols, floating-point coefficients, strings, matrices, and expressions outside the declared domain are rejected.

## Bounded semantics

Additional formula constructors: **Le**, **Ne**, **Or**, and **Implies**.
Or and Implies short-circuit left to right. Evaluation remains bounded.

- `Term`, `Formula`: base types for the supported syntax nodes.
- `Nat`, `Var`, `Add`, `Mul`: natural-number terms.
- `Eq`, `Lt`, `Not`, `And`, `Exists`, `ForAll`, `Truth`: formula constructors.
- `rank(formula, *, max_steps=10000)`: validate a formula and obtain its language rank.
- `free_variables(formula, *, max_steps=10000)`: validate and obtain its free variable names.
- `evaluate(formula, assignment=None, *, stage=None, max_steps=10000)`: bounded satisfaction, returning a Boolean only on successful evaluation.
- `OrdinaticsSemanticsError`, `MalformedSyntaxError`, `LanguageMembershipError`, `FreeVariableError`, `EvaluationLimitError`: explicit failure categories.

See [semantics](semantics.md) for binding, quotation, and budget rules.

The Hardy step budget does not bound total time or memory. The initial omega-to-the-n expansion in hardy_omega_omega is eager and is not charged as a descent step.

## Migration from 0.3.0

Transfinite dynamical-system stages need an explicit limit rule. Calls that
previously extrapolated from finite samples can now raise
UnspecifiedLimitRuleError. A callback failure is surfaced as
LimitRuleEvaluationError instead of treated as convergence. At the first
limit the callback can receive the full sampled trajectory, rather than
only its tail. Finite runs with no supported attractor no longer infer
one from extrapolated behavior. Import the exceptions from
ordinatics.dynamics. These rules do not turn finite trajectories into evidence
of transfinite convergence.

The optional evidence-bound grounding interfaces are not part of the
dependency-free smoke test. Install the verification extra only if needed.Nested symbolic Veblen terms can be constructed; arbitrary exact ordinal evaluation remains unsupported.
