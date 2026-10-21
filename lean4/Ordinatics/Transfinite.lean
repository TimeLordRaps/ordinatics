-- Ordinatics.Transfinite
-- The transfinite declarations, stated over an abstract forming substrate.
--
-- A theory that has a ground Form, a forming operation, and the four relations
-- of a filtration (similar / congruent / simulation / derives) can reach past
-- its finite stages only by declaring three things: where the finite chain ends
-- (`limit`), how to step past any position (`succ`), and how to apply a position
-- to a Form (`apply`). Those three, together with the four laws --- which
-- constrain `limit` and `succ`, and say nothing whatever about `apply` --- and
-- the position its deriver occupies, are the whole transfinite commitment. They
-- are collected here so that a theory which needs them takes on one named
-- interface rather than seven scattered axioms.
--
-- `apply` is declared and never constrained, and `apply_is_free` below proves
-- that rather than leaving it to a reading of the law list.
--
-- Nothing here is proved about the substrate. `Transfinite` is a hypothesis
-- carrier: instantiating it is an assumption, and `Ordinatics.Satisfiable`
-- exhibits a model so that the assumption is known not to be empty.

namespace Ordinatics

/-- The transfinite declarations over a forming substrate.

    The substrate is supplied as parameters: a carrier `Form`, a ground, a
    forming operation `f2f`, the four relations, and a path type with its two
    endpoint projections. `deriver` is the Form whose ordinal position this
    structure declares.

    The fields are the declarations themselves:

    * `limit` — the first position no finite `f2f`-chain from ground reaches.
    * `succ` — one position beyond any Form.
    * `apply` — application of a position to a Form. No law below mentions it.
      It carries no clause of any kind, not merely no computation clause, and
      `apply_is_free` proves the omission instead of asserting it. A theory that
      wants it constrained supplies the clause itself.

    and the laws:

    * `limitNotFinite` — the finite chain never simulates the limit.
    * `limitDerives` — some path runs from ground to the limit.
    * `succExtends` — the successor continues from, and differs from, its input.
    * `limitIsLimit` — the limit is the *least* such upper bound.
    * `deriverAtLimit` — the declared position of the deriver.

    `deriverAtLimit` is the only field that says anything about a Form the
    substrate already had. It is a declaration, not a derivation: the substrate
    does not determine where its deriver sits, and stating that it sits at the
    limit is what makes the finite-position obstructions inapplicable to it. -/
structure Transfinite
    {Form : Type} {Path : Type}
    (ground : Form) (f2f : Form → Form)
    (Similar Congruent Simulation Derives : Form → Form → Prop)
    (pathStart pathEnd : Path → Form)
    (deriver : Form) where
  limit : Form
  succ : Form → Form
  apply : Form → Form → Form
  limitNotFinite : ∀ n : Nat, ¬ Simulation (Nat.repeat f2f n ground) limit
  limitDerives :
    ∃ limitPath : Path, Similar (pathStart limitPath) ground
      ∧ Congruent (pathEnd limitPath) limit
  succExtends : ∀ x : Form, Derives x (succ x) ∧ ¬ Simulation (succ x) x
  limitIsLimit :
    ∀ y : Form, (∀ n : Nat, Derives (Nat.repeat f2f n ground) y) → Derives limit y
  deriverAtLimit : deriver = limit

namespace Transfinite

variable {Form Path : Type}
  {ground : Form} {f2f : Form → Form}
  {Similar Congruent Simulation Derives : Form → Form → Prop}
  {pathStart pathEnd : Path → Form} {deriver : Form}

/-- Abbreviation for the fully applied structure at the ambient substrate. -/
local notation "TF" =>
  Transfinite ground f2f Similar Congruent Simulation Derives pathStart pathEnd deriver

/-- The deriver is not at any finite position, because the limit is not. This is
    the consequence the declaration exists to supply: an obstruction whose
    hypothesis is "the deriver is finitely reachable from ground" cannot fire. -/
theorem deriverNotFinite (T : TF) :
    ∀ n : Nat, ¬ Simulation (Nat.repeat f2f n ground) deriver := by
  intro n step
  exact T.limitNotFinite n (T.deriverAtLimit ▸ step)

/-- Some path runs from ground to the deriver. The declaration costs finite
    reachability and returns this in its place. -/
theorem deriverDerivedByPath (T : TF) :
    ∃ limitPath : Path, Similar (pathStart limitPath) ground
      ∧ Congruent (pathEnd limitPath) deriver :=
  T.deriverAtLimit ▸ T.limitDerives

/-- The deriver derives everything every finite stage derives: it is the least
    upper bound of the finite tower, not merely past it. -/
theorem deriverIsLeastUpperBound (T : TF) :
    ∀ y : Form, (∀ n : Nat, Derives (Nat.repeat f2f n ground) y) → Derives deriver y := by
  intro y bound
  exact T.deriverAtLimit ▸ T.limitIsLimit y bound

/-- The deriver is not the top: its successor continues from it and differs. -/
theorem deriverExtends (T : TF) :
    Derives deriver (T.succ deriver) ∧ ¬ Simulation (T.succ deriver) deriver :=
  T.succExtends deriver

/-- Ground itself is at a finite position, so a substrate whose ground already
    simulated its deriver would contradict the declaration. -/
theorem groundNotDeriver (T : TF) (h : Simulation ground deriver) : False :=
  T.deriverNotFinite 0 h

-- ---------------------------------------------------------------------------
-- What the laws do not reach
--
-- The consequences above are what the declaration buys. This is what it does
-- not: one of the three data fields is not mentioned by any law, so the
-- interface splits, and an instance is a constrained part and a free function
-- carried alongside it.
-- ---------------------------------------------------------------------------

/-- The same instance with a different application.

    This elaborates *because* no law mentions `apply`: every proof field of `T`
    still has the type the rebuilt structure needs. The same move at `succ` does
    not elaborate, because `succExtends` names it, and at `limit` it does not
    either. That contrast is the content of the theorems below, and it is
    checked by the kernel rather than read off the law list. -/
def withApply (T : TF) (g : Form → Form → Form) : TF := { T with apply := g }

@[simp] theorem withApply_apply (T : TF) (g : Form → Form → Form) :
    (withApply T g).apply = g := rfl

@[simp] theorem withApply_limit (T : TF) (g : Form → Form → Form) :
    (withApply T g).limit = T.limit := rfl

@[simp] theorem withApply_succ (T : TF) (g : Form → Form → Form) :
    (withApply T g).succ = T.succ := rfl

/-- Putting an instance's own application back leaves it unchanged. -/
theorem withApply_self (T : TF) : withApply T T.apply = T := rfl

/-- The three data fields determine the instance. The five laws are `Prop`, so
    two instances agreeing on `limit`, `succ` and `apply` are equal and no
    choice of proofs distinguishes them. -/
theorem eq_of_data (T T' : TF)
    (hLimit : T.limit = T'.limit) (hSucc : T.succ = T'.succ)
    (hApply : T.apply = T'.apply) : T = T' := by
  cases T
  cases T'
  simp only at hLimit hSucc hApply
  subst hLimit
  subst hSucc
  subst hApply
  rfl

/-- **`apply` is a free factor of the interface.** Two instances that agree on
    the data the laws constrain differ by nothing but an application, and
    `withApply` carries either to the other.

    With `apply_is_free` this is a splitting: an instance of `Transfinite` is a
    `limit`, a `succ`, proofs of the five laws about those, and an entirely
    unconstrained function alongside. The laws are a statement about a pair from
    which one coordinate has been projected away. -/
theorem apply_is_a_free_factor (T T' : TF)
    (hLimit : T.limit = T'.limit) (hSucc : T.succ = T'.succ) :
    withApply T T'.apply = T' :=
  eq_of_data _ _ hLimit hSucc rfl

/-- **No law constrains `apply`.** Given any instance, *every* function whatever
    is the application of an instance with the same limit and the same
    successor. So nothing stated about `apply` alone follows from this
    interface, and no model has to be built to establish that: the freedom is
    visible in the law list and proved by rebuilding the structure.

    Compare `Ordinatics.TwoChainModel.deriver_position_not_derivable`, which is
    the same kind of claim about the deriver and costs a model plus two namings,
    because `deriverAtLimit` does mention the deriver. A field no clause mentions
    is cheaper to settle than a field one clause pins. -/
theorem apply_is_free (T : TF) (g : Form → Form → Form) :
    ∃ T' : TF, T'.apply = g ∧ T'.limit = T.limit ∧ T'.succ = T.succ :=
  ⟨withApply T g, rfl, rfl, rfl⟩

end Transfinite

end Ordinatics
