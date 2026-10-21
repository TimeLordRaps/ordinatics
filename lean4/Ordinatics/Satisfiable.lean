-- Ordinatics.Satisfiable
-- Models of `Transfinite`, so that instantiating it is known to be a consistent
-- assumption rather than an empty one.
--
-- `TwoChainModel` is the small one. The carrier is two disjoint forming chains:
-- `(n, false)` is the finite tower above ground, `(n, true)` is the chain
-- through the limit. The deriver is the head of the second chain, which is what
-- `deriverAtLimit` declares.
--
-- It models the declared clauses. It does not model infinite paths, ordinal
-- arithmetic, or any intended reading beyond the clauses themselves. In
-- particular `limitIsLimit` holds there because its antecedent is false for
-- every Form: the finite chain has no common upper bound in that carrier.
--
-- That last point is why `ReachableLimitModel` follows. A clause discharged
-- because nothing satisfies its hypothesis is not evidence that the clause is
-- consistent with the rest in any substantive way, and `limitIsLimit` is the
-- strongest of the four laws. The second model makes its antecedent satisfiable
-- -- the limit really is above the whole finite chain -- so the clause has to be
-- proved rather than sidestepped. Both models are needed: the first shows the
-- laws are satisfiable at all, the second shows they stay satisfiable when the
-- least-upper-bound clause is doing work.

import Ordinatics.Transfinite

namespace Ordinatics.TwoChainModel

abbrev Form := Nat × Bool
abbrev Path := Unit

def ground : Form := (0, false)
def f2f (x : Form) : Form := (x.1 + 1, x.2)
def limit : Form := (0, true)
def deriver : Form := limit
def succ : Form → Form := f2f
def apply (_ x : Form) : Form := x

def Similar (_ _ : Form) : Prop := True
def Congruent (x y : Form) : Prop := x = y
def Simulation (x y : Form) : Prop := x = y
def Derives (x y : Form) : Prop := ∃ n : Nat, Nat.repeat f2f n x = y

def pathStart (_ : Path) : Form := ground
def pathEnd (_ : Path) : Form := limit

theorem repeat_value (n : Nat) (x : Form) : Nat.repeat f2f n x = (x.1 + n, x.2) := by
  induction n with
  | zero => cases x; rfl
  | succ n ih => simp only [Nat.repeat, ih, f2f, Nat.add_assoc]

/-- The finite chain stays on the `false` side, so it never reaches the limit. -/
theorem finite_not_limit (n : Nat) : ¬ Simulation (Nat.repeat f2f n ground) limit := by
  simp [Simulation, limit, ground, repeat_value]

/-- No Form is above the whole finite chain: an upper bound would have to sit at
    every position at once. The least-upper-bound clause is therefore vacuous. -/
theorem no_common_upper_bound (y : Form) :
    ¬ ∀ n : Nat, Derives (Nat.repeat f2f n ground) y := by
  intro bound
  obtain ⟨k, hk⟩ := bound (y.1 + 1)
  rw [repeat_value, repeat_value] at hk
  have first := congrArg Prod.fst hk
  simp [ground] at first
  omega

def model :
    Ordinatics.Transfinite ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver where
  limit := limit
  succ := succ
  apply := apply
  limitNotFinite := finite_not_limit
  limitDerives := ⟨(), trivial, rfl⟩
  succExtends := by
    intro x
    refine ⟨⟨1, rfl⟩, ?_⟩
    intro collapse
    have first : x.1 + 1 = x.1 := congrArg Prod.fst collapse
    omega
  limitIsLimit := by
    intro y bound
    exact absurd bound (no_common_upper_bound y)
  deriverAtLimit := rfl

/-- The declaration is satisfiable: some substrate has its deriver at the limit
    while every transfinite clause holds. -/
theorem transfinite_is_satisfiable :
    Nonempty (Ordinatics.Transfinite ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver) := ⟨model⟩

end Ordinatics.TwoChainModel

-- ---------------------------------------------------------------------------
-- A model in which the least-upper-bound clause is not vacuous.
-- ---------------------------------------------------------------------------

namespace Ordinatics.ReachableLimitModel

abbrev Form := Nat × Bool
abbrev Path := Unit

def ground : Form := (0, false)
def f2f (x : Form) : Form := (x.1 + 1, x.2)
def limit : Form := (0, true)
def deriver : Form := limit
def succ : Form → Form := f2f
def apply (_ x : Form) : Form := x

def Similar (_ _ : Form) : Prop := True
def Congruent (x y : Form) : Prop := x = y
def Simulation (x y : Form) : Prop := x = y

/-- Chain reachability, and additionally: every Form derives the limit.

    The second disjunct is the whole difference from `TwoChainModel`. It makes
    the limit an actual upper bound of the finite chain, so the antecedent of
    `limitIsLimit` is satisfied by at least one Form and the clause has content
    here. -/
def Derives (x y : Form) : Prop := (∃ n : Nat, Nat.repeat f2f n x = y) ∨ y = limit

def pathStart (_ : Path) : Form := ground
def pathEnd (_ : Path) : Form := limit

theorem repeat_value (n : Nat) (x : Form) : Nat.repeat f2f n x = (x.1 + n, x.2) := by
  induction n with
  | zero => cases x; rfl
  | succ n ih => simp only [Nat.repeat, ih, f2f, Nat.add_assoc]

/-- The finite chain stays on the `false` side, so it never reaches the limit. -/
theorem finite_not_limit (n : Nat) : ¬ Simulation (Nat.repeat f2f n ground) limit := by
  simp [Simulation, limit, ground, repeat_value]

/-- The antecedent of `limitIsLimit` is witnessed: the limit is above every
    finite position. This is what fails in `TwoChainModel`. -/
theorem limit_is_upper_bound : ∀ n : Nat, Derives (Nat.repeat f2f n ground) limit :=
  fun _ => Or.inr rfl

/-- And it is the only upper bound, so the clause is not merely satisfiable but
    tight: `limitIsLimit` has exactly one case to discharge and discharges it. -/
theorem upper_bound_is_limit (y : Form)
    (bound : ∀ n : Nat, Derives (Nat.repeat f2f n ground) y) : y = limit := by
  cases bound (y.1 + 1) with
  | inr h => exact h
  | inl h =>
      exfalso
      obtain ⟨k, hk⟩ := h
      rw [repeat_value, repeat_value] at hk
      have first := congrArg Prod.fst hk
      simp [ground] at first
      omega

def model :
    Ordinatics.Transfinite ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver where
  limit := limit
  succ := succ
  apply := apply
  limitNotFinite := finite_not_limit
  limitDerives := ⟨(), trivial, rfl⟩
  succExtends := by
    intro x
    refine ⟨Or.inl ⟨1, rfl⟩, ?_⟩
    intro collapse
    have first : x.1 + 1 = x.1 := congrArg Prod.fst collapse
    omega
  limitIsLimit := by
    intro y bound
    rw [upper_bound_is_limit y bound]
    exact Or.inr rfl
  deriverAtLimit := rfl

/-- The declaration is satisfiable with the least-upper-bound clause carrying
    content: some substrate has its deriver at the limit, the limit genuinely
    above the whole finite chain, and every transfinite clause holding. -/
theorem transfinite_is_satisfiable_nonvacuously :
    Nonempty (Ordinatics.Transfinite ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver) := ⟨model⟩

end Ordinatics.ReachableLimitModel
