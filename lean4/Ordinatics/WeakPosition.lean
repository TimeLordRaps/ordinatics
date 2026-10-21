-- Ordinatics.WeakPosition
-- What it costs to state the deriver's position at `Simulation` instead of `Eq`.
--
-- `Transfinite.deriverAtLimit` is `deriver = limit`, Lean's own equality. The
-- design this interface serves states the same clause at its own top relation
-- instead --- hypermath's `L3_ordinatics.hm` writes `deriver == ordinal_limit`,
-- where `==` is closed as coincidence of struct-orbits in both directions and
-- is read as identity. The source calls the mechanized `Eq` the faithful
-- rendering and `Simulation` "the weaker thing".
--
-- It is not weaker. In this interface `Simulation` is a parameter with no laws,
-- so neither statement implies the other, and
-- `position_readings_are_incomparable` exhibits both failures at substrates
-- where every law of the interface holds:
--
--   * `ThreeChainModel` --- the deriver simulates the limit and is a different
--     Form, so the weak clause does not give the strong one;
--   * `EmptySimulationModel` --- the deriver *is* the limit and nothing
--     simulates anything, so the strong clause does not give the weak one.
--
-- Then what the weak clause does and does not buy. `Transfinite` draws exactly
-- two consequences from the position, and the weak clause treats them
-- differently. `weak_position_buys_exactly_one_consequence` is the pair:
--
--   * `deriverNotFinite` is recovered from transitivity of `Simulation` alone
--     (`TransfiniteWeak.notFiniteOfTransitive`), so that consequence costs
--     exactly one law about the top relation --- and it does cost it, since
--     `ThreeChainModel` is intransitive and the conclusion fails there;
--   * `deriverDerivedByPath` is not recovered even when `Simulation` is a full
--     equivalence (`TwoClassModel`, whose relation is proved to be one). That
--     consequence is a statement about `Congruent`, and no clause of the
--     interface relates the two relations at all.
--
-- So stating the position at the top relation loses nothing only where that
-- relation is closed as an equivalence *and* tied to the one below it. A theory
-- that closes `==` that way may state the clause there. This interface closes
-- nothing, so it states it at `Eq`.

import Ordinatics.Independence

namespace Ordinatics

/-- `Transfinite` with the deriver's position stated at `Simulation` rather than
    at `Eq`. Every other field is copied verbatim. -/
structure TransfiniteWeak {Form Path : Type}
    (ground : Form) (f2f : Form → Form)
    (Similar Congruent Simulation Derives : Form → Form → Prop)
    (pathStart pathEnd : Path → Form) (deriver : Form) where
  limit : Form
  succ : Form → Form
  apply : Form → Form → Form
  limitNotFinite : ∀ n : Nat, ¬ Simulation (Nat.repeat f2f n ground) limit
  limitDerives : ∃ limitPath : Path, Similar (pathStart limitPath) ground
    ∧ Congruent (pathEnd limitPath) limit
  succExtends : ∀ x : Form, Derives x (succ x) ∧ ¬ Simulation (succ x) x
  limitIsLimit :
    ∀ y : Form, (∀ n : Nat, Derives (Nat.repeat f2f n ground) y) → Derives limit y
  deriverAtLimit : Simulation deriver limit

namespace TransfiniteWeak

variable {Form Path : Type}
  {ground : Form} {f2f : Form → Form}
  {Similar Congruent Simulation Derives : Form → Form → Prop}
  {pathStart pathEnd : Path → Form} {deriver : Form}

/-- The weak instance still yields the deriver-free laws: the substitution
    touches the one clause that mentions the deriver and nothing else. -/
theorem toLaws
    (T : TransfiniteWeak ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver) :
    Laws ground f2f Similar Congruent Simulation Derives pathStart pathEnd :=
  ⟨T.limit, T.succ, T.limitNotFinite, T.limitDerives, T.succExtends, T.limitIsLimit⟩

/-- **Transitivity of the top relation buys the first consequence, and nothing
    less does.** `Transfinite.deriverNotFinite` rewrites along `Eq`; here the
    same conclusion follows from one law about `Simulation` and the weak clause.
    `ThreeChainModel.ground_simulates_the_deriver` shows the law is needed: the
    conclusion fails at a substrate where the weak clause holds and the top
    relation is not transitive. -/
theorem notFiniteOfTransitive
    (T : TransfiniteWeak ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver)
    (trans : ∀ x y z : Form, Simulation x y → Simulation y z → Simulation x z) :
    ∀ n : Nat, ¬ Simulation (Nat.repeat f2f n ground) deriver := by
  intro n step
  exact T.limitNotFinite n (trans _ _ _ step T.deriverAtLimit)

end TransfiniteWeak

namespace Transfinite

variable {Form Path : Type}
  {ground : Form} {f2f : Form → Form}
  {Similar Congruent Simulation Derives : Form → Form → Prop}
  {pathStart pathEnd : Path → Form} {deriver : Form}

/-- A strong instance is a weak one exactly when the top relation is reflexive.
    Without that law the implication is unavailable, and
    `EmptySimulationModel.deriver_does_not_simulate_the_limit` exhibits a
    substrate where it genuinely fails. -/
def toWeakOfRefl
    (T : Transfinite ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver)
    (refl : ∀ x : Form, Simulation x x) :
    TransfiniteWeak ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver where
  limit := T.limit
  succ := T.succ
  apply := T.apply
  limitNotFinite := T.limitNotFinite
  limitDerives := T.limitDerives
  succExtends := T.succExtends
  limitIsLimit := T.limitIsLimit
  deriverAtLimit := T.deriverAtLimit ▸ refl deriver

end Transfinite

-- ===========================================================================
-- Substrate one: the weak clause does not give the strong one.
--
-- Three forming chains. The finite chain above ground, a chain through the
-- limit, and a chain through the deriver, which is a different Form. The top
-- relation is equality together with two extra pairs: the deriver simulates the
-- limit, and ground simulates the deriver. It is deliberately not transitive ---
-- exactly the law `notFiniteOfTransitive` asks for --- and so the deriver is
-- reachable from ground while the limit is not.
-- ===========================================================================

namespace ThreeChainModel

abbrev Form := Nat × Fin 3
abbrev Path := Unit

def ground : Form := (0, 0)
def limit : Form := (0, 1)
def deriver : Form := (0, 2)
def f2f (x : Form) : Form := (x.1 + 1, x.2)
def succ : Form → Form := f2f
def apply (_ x : Form) : Form := x

def Similar (_ _ : Form) : Prop := True
def Congruent (x y : Form) : Prop := x = y
def Derives (x y : Form) : Prop := ∃ n : Nat, Nat.repeat f2f n x = y

/-- Equality, plus `deriver` above `limit` and `ground` above `deriver`. The
    missing pair is `ground`-above-`limit`, which is what makes it intransitive
    and what `limitNotFinite` needs to stay true. -/
def Simulation (x y : Form) : Prop :=
  x = y ∨ (x = deriver ∧ y = limit) ∨ (x = ground ∧ y = deriver)

def pathStart (_ : Path) : Form := ground
def pathEnd (_ : Path) : Form := limit

theorem repeat_value (n : Nat) (x : Form) : Nat.repeat f2f n x = (x.1 + n, x.2) := by
  induction n with
  | zero => cases x; rfl
  | succ n ih => simp only [Nat.repeat, ih, f2f, Nat.add_assoc]

theorem finite_not_limit (n : Nat) : ¬ Simulation (Nat.repeat f2f n ground) limit := by
  simp [Simulation, limit, ground, deriver, repeat_value]

theorem no_common_upper_bound (y : Form) :
    ¬ ∀ n : Nat, Derives (Nat.repeat f2f n ground) y := by
  intro bound
  obtain ⟨k, hk⟩ := bound (y.1 + 1)
  rw [repeat_value, repeat_value] at hk
  have first := congrArg Prod.fst hk
  simp [ground] at first
  omega

theorem forming_extends (x : Form) : ¬ Simulation (f2f x) x := by
  rintro (h | ⟨h, -⟩ | ⟨h, -⟩) <;>
    · have first := congrArg Prod.fst h
      simp only [f2f, ground, deriver] at first
      omega

def model :
    TransfiniteWeak ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver where
  limit := limit
  succ := succ
  apply := apply
  limitNotFinite := finite_not_limit
  limitDerives := ⟨(), trivial, rfl⟩
  succExtends := fun x => ⟨⟨1, rfl⟩, forming_extends x⟩
  limitIsLimit := fun y bound => absurd bound (no_common_upper_bound y)
  deriverAtLimit := Or.inr (Or.inl ⟨rfl, rfl⟩)

/-- The deriver is not the limit here, so the weak clause does not give the
    strong one: `Simulation deriver limit` holds and `deriver = limit` fails. -/
theorem deriver_is_not_the_limit : deriver ≠ limit := by decide

/-- And the first consequence fails outright. `Transfinite.deriverNotFinite`
    says no finite position simulates the deriver; here ground does. The weak
    clause alone therefore proves strictly less than the strong one, which is
    what `notFiniteOfTransitive` prices at one law. -/
theorem ground_simulates_the_deriver :
    Simulation (Nat.repeat f2f 0 ground) deriver :=
  Or.inr (Or.inr ⟨rfl, rfl⟩)

/-- And the law `notFiniteOfTransitive` asks for is the one this substrate
    denies. It has to be: ground simulates the deriver and the deriver simulates
    the limit, so transitivity would put ground at the limit, which
    `limitNotFinite` forbids. The price of the first consequence is therefore
    exactly transitivity, and no substrate can escape paying it. -/
theorem simulation_is_not_transitive :
    ¬ ∀ x y z : Form, Simulation x y → Simulation y z → Simulation x z := by
  intro trans
  exact finite_not_limit 0
    (trans _ _ _ ground_simulates_the_deriver (Or.inr (Or.inl ⟨rfl, rfl⟩)))

end ThreeChainModel

-- ===========================================================================
-- Substrate two: the strong clause does not give the weak one either.
--
-- The two-chain substrate with the top relation emptied. Nothing simulates
-- anything, which every law tolerates --- both clauses mentioning `Simulation`
-- are negative --- so the deriver sits at the limit by `Eq` while the weak
-- clause is false.
-- ===========================================================================

namespace EmptySimulationModel

abbrev Form := Nat × Bool
abbrev Path := Unit

def ground : Form := (0, false)
def limit : Form := (0, true)
def deriver : Form := limit
def f2f (x : Form) : Form := (x.1 + 1, x.2)
def succ : Form → Form := f2f
def apply (_ x : Form) : Form := x

def Similar (_ _ : Form) : Prop := True
def Congruent (x y : Form) : Prop := x = y
def Simulation (_ _ : Form) : Prop := False
def Derives (x y : Form) : Prop := ∃ n : Nat, Nat.repeat f2f n x = y

def pathStart (_ : Path) : Form := ground
def pathEnd (_ : Path) : Form := limit

theorem repeat_value (n : Nat) (x : Form) : Nat.repeat f2f n x = (x.1 + n, x.2) := by
  induction n with
  | zero => cases x; rfl
  | succ n ih => simp only [Nat.repeat, ih, f2f, Nat.add_assoc]

theorem no_common_upper_bound (y : Form) :
    ¬ ∀ n : Nat, Derives (Nat.repeat f2f n ground) y := by
  intro bound
  obtain ⟨k, hk⟩ := bound (y.1 + 1)
  rw [repeat_value, repeat_value] at hk
  have first := congrArg Prod.fst hk
  simp [ground] at first
  omega

def model :
    Transfinite ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver where
  limit := limit
  succ := succ
  apply := apply
  limitNotFinite := fun _ => id
  limitDerives := ⟨(), trivial, rfl⟩
  succExtends := fun _ => ⟨⟨1, rfl⟩, id⟩
  limitIsLimit := fun y bound => absurd bound (no_common_upper_bound y)
  deriverAtLimit := rfl

/-- The weak clause is false here while every law and the strong clause hold. -/
theorem deriver_does_not_simulate_the_limit : ¬ Simulation deriver limit := id

end EmptySimulationModel

-- ===========================================================================
-- Substrate three: an equivalence is still not enough for the path consequence.
--
-- The same three chains, with the top relation the equivalence whose only
-- non-trivial class is {deriver, limit}. Reflexive, symmetric and transitive ---
-- all three proved below rather than asserted --- so every law about `Simulation`
-- that could be added short of tying it to `Congruent` is available here. The
-- path clause still names the limit, and `Congruent` still separates the limit
-- from the deriver, so `Transfinite.deriverDerivedByPath` has no analogue.
-- ===========================================================================

namespace TwoClassModel

abbrev Form := Nat × Fin 3
abbrev Path := Unit

def ground : Form := (0, 0)
def limit : Form := (0, 1)
def deriver : Form := (0, 2)
def f2f (x : Form) : Form := (x.1 + 1, x.2)
def succ : Form → Form := f2f
def apply (_ x : Form) : Form := x

def Similar (_ _ : Form) : Prop := True
def Congruent (x y : Form) : Prop := x = y
def Derives (x y : Form) : Prop := ∃ n : Nat, Nat.repeat f2f n x = y

/-- Equality with `deriver` and `limit` identified. Unlike `ThreeChainModel`'s
    relation this one is symmetric, and so transitive. -/
def Simulation (x y : Form) : Prop :=
  x = y ∨ (x = deriver ∧ y = limit) ∨ (x = limit ∧ y = deriver)

def pathStart (_ : Path) : Form := ground
def pathEnd (_ : Path) : Form := limit

theorem repeat_value (n : Nat) (x : Form) : Nat.repeat f2f n x = (x.1 + n, x.2) := by
  induction n with
  | zero => cases x; rfl
  | succ n ih => simp only [Nat.repeat, ih, f2f, Nat.add_assoc]

theorem finite_not_limit (n : Nat) : ¬ Simulation (Nat.repeat f2f n ground) limit := by
  simp [Simulation, limit, ground, deriver, repeat_value]

theorem no_common_upper_bound (y : Form) :
    ¬ ∀ n : Nat, Derives (Nat.repeat f2f n ground) y := by
  intro bound
  obtain ⟨k, hk⟩ := bound (y.1 + 1)
  rw [repeat_value, repeat_value] at hk
  have first := congrArg Prod.fst hk
  simp [ground] at first
  omega

theorem forming_extends (x : Form) : ¬ Simulation (f2f x) x := by
  rintro (h | ⟨h, -⟩ | ⟨h, -⟩) <;>
    · have first := congrArg Prod.fst h
      simp only [f2f, ground, limit, deriver] at first
      omega

def model :
    TransfiniteWeak ground f2f Similar Congruent Simulation Derives
      pathStart pathEnd deriver where
  limit := limit
  succ := succ
  apply := apply
  limitNotFinite := finite_not_limit
  limitDerives := ⟨(), trivial, rfl⟩
  succExtends := fun x => ⟨⟨1, rfl⟩, forming_extends x⟩
  limitIsLimit := fun y bound => absurd bound (no_common_upper_bound y)
  deriverAtLimit := Or.inr (Or.inl ⟨rfl, rfl⟩)

/-- Proved, not assumed: this substrate grants every law about the top relation
    alone that a theory could reasonably declare. -/
theorem simulation_is_an_equivalence : Equivalence Simulation where
  refl _ := Or.inl rfl
  symm := by rintro _ _ (h | ⟨h₁, h₂⟩ | ⟨h₁, h₂⟩)
             · exact Or.inl h.symm
             · exact Or.inr (Or.inr ⟨h₂, h₁⟩)
             · exact Or.inr (Or.inl ⟨h₂, h₁⟩)
  trans := by
    intro a b c hab hbc
    rcases hab with rfl | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;>
      rcases hbc with rfl | ⟨h₁, rfl⟩ | ⟨h₁, rfl⟩ <;>
        simp_all [Simulation, ground, limit, deriver]

end TwoClassModel

-- ===========================================================================
-- The two statements, sorted.
-- ===========================================================================

/-- **Stated in this interface, the two readings of the position are
    incomparable.** Neither `deriver = limit` nor `Simulation deriver limit`
    implies the other, and each failure is exhibited at a substrate where every
    law of the interface holds.

    The source note in hypermath's `L3_ordinatics.hm` calls the mechanized `Eq`
    the faithful rendering and `Simulation` the weaker thing. The first half is
    right and the second is not: weaker would mean implied, and it is not
    implied. What is true is that `Eq` is the *stronger where they are
    comparable* --- once `Simulation` is reflexive, `Transfinite.toWeakOfRefl`
    gives one direction, and `ThreeChainModel` still denies the other. -/
theorem position_readings_are_incomparable :
    (Nonempty (TransfiniteWeak ThreeChainModel.ground ThreeChainModel.f2f
        ThreeChainModel.Similar ThreeChainModel.Congruent ThreeChainModel.Simulation
        ThreeChainModel.Derives ThreeChainModel.pathStart ThreeChainModel.pathEnd
        ThreeChainModel.deriver)
      ∧ ThreeChainModel.deriver ≠ ThreeChainModel.limit)
    ∧ (Nonempty (Transfinite EmptySimulationModel.ground EmptySimulationModel.f2f
        EmptySimulationModel.Similar EmptySimulationModel.Congruent
        EmptySimulationModel.Simulation EmptySimulationModel.Derives
        EmptySimulationModel.pathStart EmptySimulationModel.pathEnd
        EmptySimulationModel.deriver)
      ∧ ¬ EmptySimulationModel.Simulation EmptySimulationModel.deriver
          EmptySimulationModel.limit) :=
  ⟨⟨⟨ThreeChainModel.model⟩, ThreeChainModel.deriver_is_not_the_limit⟩,
    ⟨EmptySimulationModel.model⟩,
      EmptySimulationModel.deriver_does_not_simulate_the_limit⟩

/-- **The weak clause buys the first consequence and not the second.**

    `Transfinite` draws exactly two things from the deriver's position. The
    first, that no finite position simulates the deriver, follows from the weak
    clause given transitivity of the top relation alone. The second, that some
    path runs from ground to the deriver, is a statement about `Congruent`, and
    no clause of the interface relates `Congruent` to `Simulation` --- so it is
    not recovered however much is assumed about `Simulation` by itself. The
    second conjunct says so at `TwoClassModel`, where the top relation is proved
    to be an equivalence and identifies the deriver with the limit --- and the
    path clause still names the limit, because `Congruent` is what the path
    clause speaks and nothing relates the two. -/
theorem weak_position_buys_exactly_one_consequence :
    (∀ {Form Path : Type} {ground : Form} {f2f : Form → Form}
        {Similar Congruent Simulation Derives : Form → Form → Prop}
        {pathStart pathEnd : Path → Form} {deriver : Form},
        TransfiniteWeak ground f2f Similar Congruent Simulation Derives
            pathStart pathEnd deriver →
          (∀ x y z : Form, Simulation x y → Simulation y z → Simulation x z) →
            ∀ n : Nat, ¬ Simulation (Nat.repeat f2f n ground) deriver)
    ∧ (Equivalence TwoClassModel.Simulation
      ∧ Nonempty (TransfiniteWeak TwoClassModel.ground TwoClassModel.f2f
        TwoClassModel.Similar TwoClassModel.Congruent TwoClassModel.Simulation
        TwoClassModel.Derives TwoClassModel.pathStart TwoClassModel.pathEnd
        TwoClassModel.deriver)
      ∧ ¬ ∃ p : TwoClassModel.Path,
            TwoClassModel.Similar (TwoClassModel.pathStart p) TwoClassModel.ground
            ∧ TwoClassModel.Congruent (TwoClassModel.pathEnd p)
                TwoClassModel.deriver) :=
  ⟨fun T trans => TransfiniteWeak.notFiniteOfTransitive T trans,
    TwoClassModel.simulation_is_an_equivalence, ⟨TwoClassModel.model⟩, by
      rintro ⟨p, -, hEnd⟩
      cases p
      simp only [TwoClassModel.Congruent, TwoClassModel.pathEnd,
        TwoClassModel.limit, TwoClassModel.deriver] at hEnd
      exact absurd (congrArg Prod.snd hEnd) (by decide)⟩

end Ordinatics
