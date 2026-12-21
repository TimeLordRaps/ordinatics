"""Independent sample-level audit, intentionally not using receipt internals."""
from dataclasses import replace
from fractions import Fraction as Q
from operator import add, mul, sub, truediv
from random import Random

from ordinatics.calculation_receipts import calculation_receipt, verify_receipt

rng = Random(20261220)
ops = {"add": add, "sub": sub, "mul": mul, "div": truediv}
stages = (1, 2, 3, 7, 23, 101, 4096)

def tree(depth):
    if depth == 0 or rng.randrange(4) == 0:
        return ("poly", tuple(rng.randint(-3, 3) for _ in range(rng.randint(1, 4))))
    if rng.randrange(5) == 0:
        return ("neg", tree(depth-1))
    return (rng.choice(tuple(ops)), tree(depth-1), tree(depth-1))

def direct(e, x):
    op, *args = e
    if op == "poly":
        return sum((c*x**i for i,c in enumerate(args[0])), Q(0))
    if op == "neg":
        return -direct(args[0],x)
    return ops[op](direct(args[0],x), direct(args[1],x))

def expected(e,n):
    try:
        return direct(e,Q(1,n))
    except ZeroDivisionError:
        return None

issued = empty = sampled = rejects = 0
for _ in range(400):
    e = tree(4)
    reference = tuple((n, expected(e,n)) for n in stages)
    try:
        r = calculation_receipt(e, stages=stages)
    except ZeroDivisionError:
        assert all(val is None for _,val in reference)
        empty += 1
        continue
    assert r.samples == reference
    assert verify_receipt(r, expression=e, stages=stages)
    altered = replace(r, eventual_sign=(r.eventual_sign + 2) % 3 - 1)
    assert altered.eventual_sign != r.eventual_sign
    assert not verify_receipt(altered, expression=e, stages=stages)
    rejects += 1
    issued += 1
    sampled += len(stages)
print(f"400 generated trees: {issued} issued, {empty} empty-domain rejections, "
      f"{sampled} stage matches, {rejects} forged signs rejected")
