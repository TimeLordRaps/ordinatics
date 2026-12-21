from ordinatics import Eq, Implies, Le, Nat, Ne, Or, Var, evaluate, free_variables


def test_new_public_bounded_formula_exports_and_truth_tables():
    t, f = Eq(Nat(0), Nat(0)), Eq(Nat(0), Nat(1))
    cases = ((t, t), (t, f), (f, t), (f, f))
    assert [evaluate(Or(x, y)) for x, y in cases] == [True, True, True, False]
    assert [evaluate(Implies(x, y)) for x, y in cases] == [True, False, True, True]
    assert evaluate(Le(Nat(2), Nat(2)))
    assert not evaluate(Ne(Nat(2), Nat(2)))
    assert free_variables(Implies(t, Ne(Var("x"), Nat(0)))) == frozenset({"x"})
