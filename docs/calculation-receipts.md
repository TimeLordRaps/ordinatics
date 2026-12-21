# Checkable rational-germ receipts

The existing germ stores a normalized rational function. A receipt starts from
a bounded tuple expression, which preserves the division nodes **before**
cancellation.

```python
from ordinatics.calculation_receipts import calculation_receipt, verify_receipt

one = ("poly", (1,))
one_minus_t = ("poly", (1, -1))  # ascending exact rational coefficients
expr = ("div", one, ("div", one, one_minus_t))
r = calculation_receipt(expr, stages=(1, 2, 11))
assert verify_receipt(r, expression=expr, stages=(1, 2, 11))
assert r.standard_part == 1
assert r.samples[0] == (1, None)  # original expression is undefined
```

`poly`, `neg`, `add`, `sub`, `mul`, and `div` are supported. There is no
string parser. At each division, both operands must be defined and the divisor
nonzero. The receipt preserves all these conditions, including nested ones.
An identically zero divisor leaves an empty domain and raises. Inputs are
limited to 128 nodes, depth 32, degree 64, 256 bits per coefficient component,
and 64 explicitly requested positive integer sample stages. Limits apply to
raw intermediate fractions too; an expression may be rejected even if its
simplified value would fit.

Issuance uses the optional symbolic dependency for normalization. Verification
replays the typed expression using Python's exact Fraction arithmetic; it
checks the cross-product identity, guards, eventual sign, standard part or
signed infinity, and each requested sample at epsilon = 1/n. Verification does
not use SymPy. The verifier checks equality to the submitted representative,
not whether its coefficients are coprime. Supply the expected expression and
stages from the caller, not only from the receipt. An undefined sample is not
the same as an unbounded standard-part result. Samples are not a list of every
excluded stage; guards encode the conditions at other stages. If an input was
already simplified upstream, a receipt cannot reconstruct that earlier domain.

This is an in-process Python receipt, not a portable serialization or a
signed proof. The separate Lean bridge establishes the underlying rational
function semantics; it does not verify this Python implementation.
