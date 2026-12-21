import itertools

import pytest

from ordinatics import (
    ZERO,
    Add,
    And,
    Eq,
    EvaluationLimitError,
    Exists,
    ForAll,
    FreeVariableError,
    MalformedSyntaxError,
    Nat,
    Not,
    Truth,
    Var,
    evaluate,
    free_variables,
    substitute,
)


def test_capture_counterexample_renames_binder_and_replaces_x():
    f = Exists("y", Nat(3), Eq(Var("x"), Var("y")))
    g = substitute(f, "x", Var("y"))
    assert g.variable != "y"
    assert free_variables(g) == {"y"}
    assert evaluate(g, {"y": 2})
    assert not evaluate(g, {"y": 3})


def test_inner_bound_sees_outer_binder_but_inner_body_sees_inner_binder():
    f = Exists("y", Nat(4), Exists("y", Var("y"), Eq(Var("x"), Var("y"))))
    g = substitute(f, "x", Var("y"))
    assert g.variable != g.body.variable
    assert g.body.bound == Var(g.variable)
    assert g.body.body.right == Var(g.body.variable)
    for y in range(6):
        assert evaluate(g, {"y": y}) == evaluate(f, {"x": y})


def test_target_binder_shadows_body_but_not_its_own_bound():
    f = ForAll("x", Var("x"), Eq(Var("x"), Var("x")))
    assert substitute(f, "x", Var("y")) == ForAll("x", Var("y"), f.body)


def test_generated_name_does_not_capture_existing_free_name():
    f = Exists("y", Nat(6), And(Eq(Var("x"), Var("y")), Eq(Var("_ord_bound_0"), Nat(3))))
    g = substitute(f, "x", Var("y"))
    assert g.variable not in {"_ord_bound_0", "x", "y"}
    assert free_variables(g) == {"_ord_bound_0", "y"}


def test_sharing_same_node_across_distinct_scopes_does_not_mix_results():
    shared = Eq(Var("x"), Var("y"))
    f = And(Exists("y", Nat(3), shared), Exists("x", Nat(3), shared))
    g = substitute(f, "x", Nat(1))
    assert g.left.body.left == Nat(1)
    assert g.right.body == shared
    assert free_variables(g) == {"y"}


def test_closed_quotation_is_unchanged_and_open_quotation_still_rejected():
    q = Truth(ZERO, Exists("x", Nat(2), Eq(Var("x"), Nat(1))))
    assert substitute(And(q, Eq(Var("x"), Nat(1))), "x", Nat(1)).left is q
    open_quote = Truth(ZERO, Eq(Var("x"), Nat(1)))
    with pytest.raises(FreeVariableError):
        substitute(open_quote, "x", Nat(1))


def test_semantic_substitution_law_on_180_bounded_cases():
    terms = (Var("y"), Var("z"), Add(Var("y"), Nat(1)), Nat(2))
    x, y, z = map(Var, ("x", "y", "z"))
    fs = (
        Eq(x, y),
        Exists("y", Nat(4), Eq(x, y)),
        ForAll("x", Nat(2), Eq(x, y)),
        Exists("y", z, Exists("z", y, Eq(x, z))),
        ForAll("z", x, Eq(z, y)),
    )
    for f, t, yv, zv in itertools.product(fs, terms, range(3), range(3)):
        env = {"y": yv, "z": zv}
        replacement = zv if t == z else yv if t == y else yv + 1 if type(t) is Add else 2
        assert evaluate(substitute(f, "x", t), env) == evaluate(f, {**env, "x": replacement})


def test_deep_input_uses_stacks_and_budget_exhaustion_is_not_a_result():
    f = Eq(Var("x"), Nat(3))
    for _ in range(1400):
        f = Not(f)
    with pytest.raises(EvaluationLimitError):
        substitute(f, "x", Nat(3), max_steps=300)
    g = substitute(f, "x", Nat(3), max_steps=30_000)
    assert evaluate(g, max_steps=30_000)


def test_invalid_names_replacements_budget_and_malformed_graph_are_rejected():
    with pytest.raises(MalformedSyntaxError):
        substitute(Var("x"), "x x", Nat(1))
    with pytest.raises(MalformedSyntaxError):
        substitute(Var("x"), "x", Eq(Nat(0), Nat(0)))
    with pytest.raises(MalformedSyntaxError):
        substitute(Var("x"), "x", Nat(1), max_steps=True)
    cyc = Not(Eq(Var("x"), Nat(0)))
    object.__setattr__(cyc, "body", cyc)
    with pytest.raises(MalformedSyntaxError):
        substitute(cyc, "x", Nat(0))
