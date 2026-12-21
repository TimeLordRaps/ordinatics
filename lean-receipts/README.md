# Ordinatics calculation receipts: Lean verification

This is a separate proof lane for the calculation-receipts patch on the
Ordinatics hyperreal-system review snapshot. It does not change the package's
dependencies or default toolchain.

## What Lean verifies

- For every typed rational expression and rational evaluation point, compiling
  to an unreduced fraction and retained division guards preserves partial
  evaluation, including nested undefined points (expression_sampling).
  Satisfying the guards implies a nonzero raw denominator (compile_den_nonzero).
- Cross-multiplication certifies equality wherever both denominators are
  nonzero (normalized_value), and equality in the hyperreal interpretation
  if the denominators are nonzero polynomials (normalization_preserves_hyperreal).
  This equality does not license replacing the original domain.
- The coefficient factorization verifies eventual sign at positive reciprocal
  stages, the finite standard part, or signed unboundedness. In particular a
  pole is not an ordinary finite standard part of zero.
- The fixture generator reads the actual Python receipt objects. Lean checks
  their unreduced fraction, guards, cross-product identity, normalized
  denominator, sign/limit claims and all three submitted values at n=1,2,11.
  For the zero fixture it proves zero numerator and zero standard part.
  Fixture coverage includes left-out inner holes, multiplication by zero
  without domain expansion, late sign change, both pole signs, a finite
  negative limit, a quadratic difference quotient and a right-endpoint sum.

## Reproduce

Use Lean 4.35.0 and Mathlib commit
56a005855ea17e0b0958f73ec801ae140b0a1679 with its dependencies and cache
already available. Use the Ordinatics snapshot with the prior calculation
receipt patch applied and the optional symbolic dependency available.

    python check_receipts.py --mathlib PATH_TO_PINNED_MATHLIB \
      --ordinatics-src PATH_TO_PATCHED_ORDINATICS_SRC --output NEW_SCRATCH_FOLDER

The driver runs warnings-as-errors. Its five negative controls alter one field
at a time: nested undefined sample, normalized numerator, eventual sign,
standard part, or a required guard. An unrelated compilation failure is not
counted as a successful rejection. For the already-generated positive file
in this bundle you can also run from the pinned Mathlib root:

    lake env lean ABSOLUTE_PATH_TO_positive-review.lean -DwarningAsError=true

The Python audit is independent of the normalization backend's evaluation:
run audit_receipts.py with the same patched Ordinatics source on PYTHONPATH.

## Boundary

The checked claims are Lean theorems about the typed expressions and exact
numbers in the generated source, not a formal verification of the Python
program, its resource budget, the generator, or SymPy. The checker does not
replace an original domain that was discarded before issuance, prove
coprimality of the normalized fraction, or prove the whole calculus runtime.
No automatic Lean invocation is wired to Ordinatics or Grounded Hypercalculi.
Only run trusted Lean source; this is not a sandbox for arbitrary Lean files.
