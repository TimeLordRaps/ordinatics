"""Export exact Lean goals from real Ordinatics receipt objects, never proof assumptions."""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from ordinatics.calculation_receipts import calculation_receipt

P = lambda *cs: ("poly", cs)
ONE, T, H = P(1), P(0, 1), P(1, -1)
NESTED = ("div", ONE, ("div", ONE, H))
CASES = {
    "canceled": ("div", H, H),
    "nested": NESTED,
    "plain": H,
    "masked": ("mul", P(0), NESTED),
    "lateSign": P(1, -101),
    "positivePole": ("div", ONE, T),
    "negativePole": ("neg", ("div", ONE, T)),
    "tiny": T,
    "signedDenominator": ("div", ONE, P(-2, 1)),
    "quadraticDerivative": ("div", ("sub", ("mul", P(3, 1), P(3, 1)), P(9)), T),
    "rightSum": ("add", P(Fraction(1, 2)), ("div", ONE, ("mul", P(2), ("add", ("div", P(2), T), ONE)))),
}

def rat(q):
    q = Fraction(q)
    a, b = q.numerator, q.denominator
    return str(a) if b == 1 else f"({a} / {b})"

def coeffs(cs):
    return "[" + ", ".join(map(rat, cs)) + "]"

def poly(cs):
    return f"(fromAscending {coeffs(cs)})"

def expression(e):
    tag, *args = e
    if tag == "poly":
        return f"(.poly {coeffs(args[0])})"
    if tag == "neg":
        return f"(.neg {expression(args[0])})"
    return f"(.binary .{tag} {expression(args[0])} {expression(args[1])})"

def emit(name, r):
    expr = name + "Expr"
    p, q = map(poly, (r.normalized_numerator, r.normalized_denominator))
    sign = "<" if r.eventual_sign > 0 else ">"
    rawp, rawq = map(poly, (r.raw_numerator, r.raw_denominator))
    guards = "[" + ", ".join(map(poly, r.domain_guards)) + "]"
    lines = [
        f"def {expr} : Expression := {expression(r.expression)}",
        f"theorem {name}Raw : {expr}.compile.num = {rawp} ∧",
        f"    {expr}.compile.den = {rawq} ∧ {expr}.compile.guards = {guards} := by",
        f"  norm_num [{expr}, Expression.compile, Raw.join, fromAscending] <;> (repeat' constructor) <;> (apply Polynomial.funext; intro x; norm_num <;> ring)",
        f"theorem {name}Identity : {rawp} * {q} = {p} * {rawq} := by",
        "  norm_num [fromAscending] <;> (repeat' constructor) <;> (apply Polynomial.funext; intro x; norm_num <;> ring)",
        f"theorem {name}Denominator : {q} ≠ 0 := by",
        "  intro h",
        f"  have hh := congrArg (fun z : ℚ[X] => z.coeff {len(r.normalized_denominator)-1}) h",
        "  norm_num [fromAscending, coeff_add, coeff_X_mul] at hh",
    ]
    for n, value in r.samples:
        result = "none" if value is None else f"some ({rat(value)} : ℚ)"
        lines += [
            f"theorem {name}Sample{n} : {expr}.compile.sample (({n} : ℚ)⁻¹) = {result} := by",
            "  rw [expression_sampling]",
            f"  norm_num [{expr}, Expression.eval, Op.run, horner, Bind.bind, Option.bind, Option.map]",
        ]
    if not r.eventual_sign:
        assert r.limit_kind == "finite" and r.standard_part == 0
        lines += [
            f"theorem {name}Zero : {p} = 0 := by simp [fromAscending]",
            f"theorem {name}Part : ArchimedeanClass.stdPart (interpret {p} {q}) = 0 := by",
            f"  rw [{name}Zero, standard_part_zero]",
        ]
    else:
        i = next(i for i, a in enumerate(r.normalized_numerator) if a)
        j = next(j for j, a in enumerate(r.normalized_denominator) if a)
        a, b = map(poly, (r.normalized_numerator[i:], r.normalized_denominator[j:]))
        lines += [
            f"private theorem {name}FactorP : {p} = X ^ {i} * {a} := by",
            "  norm_num [fromAscending] <;> (repeat' constructor) <;> (apply Polynomial.funext; intro x; norm_num <;> ring)",
            f"private theorem {name}FactorQ : {q} = X ^ {j} * {b} := by",
            "  norm_num [fromAscending] <;> (repeat' constructor) <;> (apply Polynomial.funext; intro x; norm_num <;> ring)",
            f"theorem {name}Sign : ∀ᶠ n in Filter.atTop, 0 {sign} evaluate {p} {q} n := by",
            f"  rw [{name}FactorP, {name}FactorQ]",
            f"  apply {'eventual_pos_factored' if r.eventual_sign > 0 else 'eventual_neg_factored'}",
            "  all_goals norm_num [realEval, fromAscending, Polynomial.eval₂_at_zero, mul_pos_iff, mul_neg_iff]",
        ]
        if r.limit_kind == "finite":
            lines += [
                f"theorem {name}Part : ArchimedeanClass.stdPart (interpret {p} {q}) = ({rat(r.standard_part)} : ℝ) := by",
                f"  rw [stdPart_factored _ _ _ _ {i} {j} {name}FactorP {name}FactorQ]",
                "  all_goals norm_num [realEval, fromAscending, Polynomial.eval₂_at_zero]",
            ]
        else:
            assert r.standard_part is None
            assert r.limit_kind == ("positive_infinity" if r.eventual_sign > 0 else "negative_infinity")
            lines += [
                f"theorem {name}Unbounded : ArchimedeanClass.mk (interpret {p} {q}) < 0 := by",
                f"  apply pole_factored _ _ _ _ {i} {j} {name}FactorP {name}FactorQ",
                "  all_goals norm_num [realEval, fromAscending, Polynomial.eval₂_at_zero]",
            ]
    return "\n".join(lines)

def main():
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument("output", type=Path)
    cli.add_argument("--tamper", choices=("hole", "value", "sign", "part", "guards"))
    args = cli.parse_args()
    out = ["namespace Ordinatics.ReceiptProof", "open Polynomial Filter",
           "open Ordinatics.HyperrealBridge", "open scoped Topology", "set_option linter.unusedTactic false", "set_option linter.unreachableTactic false",
           "set_option linter.unnecessarySeqFocus false"]
    for name, e in CASES.items():
        r = calculation_receipt(e, stages=(1, 2, 11))
        if args.tamper == "hole" and name == "nested":
            r = replace(r, samples=((1, Fraction(0)), *r.samples[1:]))
        if args.tamper == "value" and name == "nested":
            r = replace(r, normalized_numerator=(Fraction(1), Fraction(1)))
        if args.tamper == "sign" and name == "lateSign":
            r = replace(r, eventual_sign=-1)
        if args.tamper == "guards" and name == "nested":
            r = replace(r, domain_guards=r.domain_guards[1:])
        if args.tamper == "part" and name == "nested":
            r = replace(r, standard_part=Fraction(0))
        out.append(emit(name, r))
    out += ["#print axioms nestedSample1", "#print axioms nestedPart",
            "#print axioms positivePoleUnbounded", "end Ordinatics.ReceiptProof"]
    args.output.write_bytes(("\n\n".join(out) + "\n").encode("utf-8"))

if __name__ == "__main__":
    main()
