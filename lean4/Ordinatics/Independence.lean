-- Ordinatics.Independence
-- Why the deriver's position has to be declared.
--
-- `Transfinite` bundles four laws about the substrate with one clause about the
-- deriver. The four laws never mention the deriver: read the structure and every
-- occurrence of `deriver` is inside `deriverAtLimit` alone. This file turns that
-- observation into a proof, because the design rests on it.
--
-- `Laws` is the deriver-free content, extracted. `Transfinite.toLaws` shows it
-- really is all of that content. Then at the two-chain substrate the laws hold,
-- the structure is inhabited when the deriver is named as the limit, and it is
-- not inhabited when the deriver is named as ground. Nothing separates those two
-- cases except `deriverAtLimit`.
--
-- So no derivation of the deriver's position from the laws exists: a substrate
-- can satisfy every law while its deriver sits elsewhere. Declaring the position
-- adds content the laws do not contain. That is the precise sense in which it is
-- a declaration rather than a derivation, and it is what the consequences in
-- `Transfinite` are paying for.
--
-- `apply` is deliberately absent from `Laws`: the structure constrains it with no
-- clause at all, so it carries no deriver-free content to extract. That absence
-- is itself proved --- `Transfinite.apply_is_free` --- and the last group of
-- theorems here separates the two kinds of underdetermination this file is
-- about. The deriver's position is undetermined *between two namings* and needs
-- a model and a refutation to show it. `apply` is undetermined between all its
-- values at once and needs neither. `succ` and `limit` are not free in either
-- sense, and the same substrate refutes them outright.

import Ordinatics.Satisfiable

namespace Ordinatics

/-- The four substrate laws of `Transfinite`, with the deriver removed.

    `limit` and `succ` are existentially quantified because they are data the
    laws constrain; `apply` is omitted because no law constrains it. Every
    `Transfinite` yields this (`Transfinite.toLaws`), and this mentions no
    deriver, so it is exactly the part of the interface that is about the
    substrate alone. -/
def Laws {Form Path : Type}
    (ground : Form) (f2f : Form → Form)
    (Similar Congruent Simulation Derives : Form → Form → Prop)
    (pathStart pathEnd : Path → Form) : Prop :=
  ∃ (limit : Form) (succ : Form → Form),
    (∀ n : Nat, ¬ Simulation (Nat.repeat f2f n ground) limit)
    ∧ (∃ limitPath : Path, Similar (pathStart limitPath) ground
        ∧ Congruent (pathEnd limitPath) limit)
    ∧ (∀ x : Form, Derives x (succ x) ∧ ¬ Simulation (succ x) x)
    ∧ (∀ y : Form, (∀ n : Nat, Derives (Nat.repeat f2f n ground) y)
        → Derives limit y)

namespace Transfinite

variable {Form Path : Type}
  {ground : Form} {f2f : Form → Form}
  {Similar Congruent Simulation Derives : Form → Form → Prop}
  {pathStart pathEnd : Path → Form} {deriver : Form}

/-- Every instance yields the deriver-free laws, whichever Form is named as the
    deriver. The deriver argument is discharged without being used, which is the
    formal content of "the laws do not mention it". -/
theorem toLaws
    (T : Transfinite ground f2f Similar Congruent Simulation Derives
          pathStart pathEnd deriver) :
    Laws ground f2f Similar Congruent Simulation Derives pathStart pathEnd :=
  ⟨T.limit, T.succ, T.limitNotFinite, T.limitDerives, T.succExtends, T.limitIsLimit⟩

end Transfinite

namespace TwoChainModel

/-- The laws hold at this substrate. Read off the model, so this assumes nothing
    beyond `Ordinatics.Satisfiable`. -/
theorem laws_hold :
    Laws ground f2f Similar Congruent Simulation Derives pathStart pathEnd :=
  model.toLaws

/-- Naming ground as the deriver leaves every law intact and makes the structure
    uninhabitable. The obstruction is `deriverAtLimit` and nothing else: the
    limit-path clause forces the structure's own `limit` field to be this
    substrate's limit, and ground is not it. -/
theorem no_transfinite_at_ground :
    ¬ Nonempty (Transfinite ground f2f Similar Congruent Simulation Derives
        pathStart pathEnd ground) := by
  rintro ⟨T⟩
  obtain ⟨_, _, hEnd⟩ := T.limitDerives
  have hLimit : limit = T.limit := hEnd
  have hGround : ground = limit := by rw [T.deriverAtLimit, ← hLimit]
  exact absurd (congrArg Prod.snd hGround) (by decide)

/-- **The deriver's position is not derivable from the laws.**

    All three conjuncts hold at one substrate: the laws are satisfied, the
    structure is inhabited with the deriver at the limit, and it is not inhabited
    with the deriver at ground. Since `Laws` is the whole deriver-free content of
    `Transfinite` (`Transfinite.toLaws`) and it is indifferent between those two
    cases, the difference is carried entirely by `deriverAtLimit`.

    A derivation of the position from the laws would be a proof that `Laws`
    implies the deriver is the limit. The second and third conjuncts exhibit one
    substrate satisfying `Laws` under both namings, so no such proof exists. The
    position must be declared. -/
theorem deriver_position_not_derivable :
    Laws ground f2f Similar Congruent Simulation Derives pathStart pathEnd
    ∧ Nonempty (Transfinite ground f2f Similar Congruent Simulation Derives
        pathStart pathEnd deriver)
    ∧ ¬ Nonempty (Transfinite ground f2f Similar Congruent Simulation Derives
        pathStart pathEnd ground) :=
  ⟨laws_hold, ⟨model⟩, no_transfinite_at_ground⟩

/-- Every function whatever is the application of some instance at this
    substrate. `Transfinite.apply_is_free` is the general statement; this is it
    somewhere the structure is known to be inhabited, so the claim is not
    vacuously about an empty family. -/
theorem every_apply_is_realised (g : Form → Form → Form) :
    ∃ T : Transfinite ground f2f Similar Congruent Simulation Derives
        pathStart pathEnd deriver, T.apply = g :=
  ⟨model.withApply g, rfl⟩

/-- `succ` is not free the same way. Identity is the application of some
    instance and the successor of none: `succExtends` requires a successor to
    differ from its input, and this substrate reads differing as inequality. -/
theorem identity_is_no_successor :
    ¬ ∃ T : Transfinite ground f2f Similar Congruent Simulation Derives
        pathStart pathEnd deriver, T.succ = id := by
  rintro ⟨T, hSucc⟩
  have step := (T.succExtends ground).2
  rw [hSucc] at step
  exact step rfl

/-- Nor is `limit`. Ground is the limit of no instance, because `limitNotFinite`
    at `n = 0` is exactly the denial. -/
theorem ground_is_no_limit :
    ¬ ∃ T : Transfinite ground f2f Similar Congruent Simulation Derives
        pathStart pathEnd deriver, T.limit = ground := by
  rintro ⟨T, hLimit⟩
  exact T.limitNotFinite 0 hLimit.symm

/-- **Of the three data fields, exactly one is unconstrained.**

    The first conjunct is a surjection: the projection to `apply` hits every
    function. The other two are refutations at named values, so the projections
    to `succ` and to `limit` hit neither `id` nor `ground`.

    Read against `deriver_position_not_derivable` this sorts the interface into
    three cases, and the sorting is by *how many laws mention the symbol* rather
    than by anything about what the symbol means. `limit` is named by three laws
    and `succ` by one, and both are constrained. `apply` is named by none and is
    free. `deriver` is named by one law which is an equation pinning it, so it is
    determined by the declaration and underivable without it --- which took a
    model and a second naming to establish, while the `apply` case takes neither.

    The count is therefore worth running before any model is built. A field no
    clause mentions cannot be constrained by the clauses, and there is nothing to
    look for. -/
theorem only_apply_is_unconstrained :
    (∀ g : Form → Form → Form,
      ∃ T : Transfinite ground f2f Similar Congruent Simulation Derives
          pathStart pathEnd deriver, T.apply = g)
    ∧ (¬ ∃ T : Transfinite ground f2f Similar Congruent Simulation Derives
          pathStart pathEnd deriver, T.succ = id)
    ∧ (¬ ∃ T : Transfinite ground f2f Similar Congruent Simulation Derives
          pathStart pathEnd deriver, T.limit = ground) :=
  ⟨every_apply_is_realised, identity_is_no_successor, ground_is_no_limit⟩

end TwoChainModel

end Ordinatics
