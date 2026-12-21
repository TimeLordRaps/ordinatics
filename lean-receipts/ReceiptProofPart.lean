
namespace Ordinatics.ReceiptProof
open Polynomial Filter
open Ordinatics.HyperrealBridge

inductive Op where
  | add | sub | mul | div
  deriving DecidableEq

inductive Expression where
  | poly (coeffs : List ℚ)
  | neg (e : Expression)
  | binary (op : Op) (a b : Expression)

structure Raw where
  num : ℚ[X]
  den : ℚ[X]
  guards : List ℚ[X]

def Op.run (op : Op) (a b : ℚ) : Option ℚ :=
  match op with
  | .add => some (a + b)
  | .sub => some (a - b)
  | .mul => some (a * b)
  | .div => if b = 0 then none else some (a / b)

def Expression.eval (x : ℚ) : Expression → Option ℚ
  | .poly cs => some (horner x cs)
  | .neg e => (e.eval x).map Neg.neg
  | .binary op a b => do
      let av ← a.eval x
      let bv ← b.eval x
      op.run av bv

noncomputable def Raw.join (op : Op) (a b : Raw) : Raw :=
  match op with
  | .add => ⟨a.num*b.den + b.num*a.den, a.den*b.den, a.guards ++ b.guards⟩
  | .sub => ⟨a.num*b.den - b.num*a.den, a.den*b.den, a.guards ++ b.guards⟩
  | .mul => ⟨a.num*b.num, a.den*b.den, a.guards ++ b.guards⟩
  | .div => ⟨a.num*b.den, a.den*b.num, a.guards ++ b.guards ++ [b.num]⟩

noncomputable def Expression.compile : Expression → Raw
  | .poly cs => ⟨fromAscending cs, 1, []⟩
  | .neg e => let a := e.compile; ⟨-a.num, a.den, a.guards⟩
  | .binary op a b => .join op a.compile b.compile

def Raw.Good (a : Raw) (x : ℚ) : Prop :=
  ∀ g ∈ a.guards, g.eval x ≠ 0

noncomputable def Raw.sample (a : Raw) (x : ℚ) : Option ℚ := open Classical in
  if a.Good x then some (a.num.eval x / a.den.eval x) else none


@[simp] theorem good_join (op : Op) (a b : Raw) (x : ℚ) :
    (a.join op b).Good x ↔ a.Good x ∧ b.Good x ∧ (op = .div → b.num.eval x ≠ 0) := by
  cases op <;> simp [Raw.Good, Raw.join, or_imp, forall_and]

theorem compile_den_nonzero (e : Expression) (x : ℚ) :
    (e.compile).Good x → (e.compile).den.eval x ≠ 0 := by
  induction e with
  | poly cs => simp [Expression.compile]
  | neg e ih => exact ih
  | binary op a b ha hb =>
    rw [Expression.compile, good_join]
    rintro ⟨ag, bg, hg⟩
    cases op with
    | add => simpa [Raw.join] using mul_ne_zero (ha ag) (hb bg)
    | sub => simpa [Raw.join] using mul_ne_zero (ha ag) (hb bg)
    | mul => simpa [Raw.join] using mul_ne_zero (ha ag) (hb bg)
    | div => simpa [Raw.join] using mul_ne_zero (ha ag) (hg rfl)

set_option linter.unusedSimpArgs false in
theorem join_sample (op : Op) (a b : Raw) (x : ℚ)
    (ha : a.Good x → a.den.eval x ≠ 0) (hb : b.Good x → b.den.eval x ≠ 0) :
    (a.join op b).sample x =
      (a.sample x).bind (fun av => (b.sample x).bind (op.run av)) := by
  classical
  by_cases ag : a.Good x <;> by_cases bg : b.Good x
  · have had := ha ag
    have hbd := hb bg
    cases op with
    | add => simp [Raw.sample, ag, bg, Op.run]; simp [Raw.join]; field_simp
    | sub => simp [Raw.sample, ag, bg, Op.run]; simp [Raw.join]; field_simp
    | mul => simp [Raw.sample, ag, bg, Op.run]; simp [Raw.join]; field_simp
    | div =>
      by_cases bz : b.num.eval x = 0
      · simp [Raw.sample, ag, bg, Op.run, bz]
      · simp [Raw.sample, ag, bg, Op.run, bz, hbd]; simp [Raw.join]; field_simp
  · simp [Raw.sample, ag, bg]
  · simp [Raw.sample, ag]
  · simp [Raw.sample, ag]

set_option linter.unusedSimpArgs false in
set_option linter.unusedTactic false in
theorem expression_sampling (e : Expression) (x : ℚ) :
    e.compile.sample x = e.eval x := by
  classical
  induction e with
  | poly cs => simp [Expression.compile, Raw.sample, Raw.Good, Expression.eval, eval_fromAscending]
  | neg e ih =>
      rw [Expression.eval, ← ih]
      have hg : (Expression.neg e).compile.Good x ↔ e.compile.Good x := Iff.rfl
      by_cases h : e.compile.Good x
      · simp [Raw.sample, hg, h]
        simp [Expression.compile, neg_div]
      · simp [Raw.sample, hg, h]
  | binary op a b ha hb =>
      rw [Expression.compile, join_sample op _ _ _ (compile_den_nonzero a x)
        (compile_den_nonzero b x), ha, hb]
      rfl

/-- Cross-multiplication transfers the checked value, but not the input domain. -/
theorem normalized_value (a : Raw) (p q : ℚ[X]) (x : ℚ)
    (ha : a.den.eval x ≠ 0) (hq : q.eval x ≠ 0)
    (hid : a.num*q = p*a.den) :
    a.num.eval x / a.den.eval x = p.eval x / q.eval x := by
  apply (div_eq_div_iff ha hq).2
  simpa using congrArg (fun t : ℚ[X] => t.eval x) hid

theorem normalization_preserves_hyperreal (a : Raw) (p q : ℚ[X])
    (ha : a.den ≠ 0) (hq : q ≠ 0) (hid : a.num*q = p*a.den) :
    interpret a.num a.den = interpret p q := by
  apply (div_eq_div_iff (atEps_ne_zero _ ha) (atEps_ne_zero _ hq)).2
  simpa using congrArg (fun t : ℚ[X] => atEps t) hid


theorem eventual_pos_factored (a b : ℚ[X]) (i j : ℕ)
    (h : (0 < realEval a 0 ∧ 0 < realEval b 0) ∨ (realEval a 0 < 0 ∧ realEval b 0 < 0)) :
    ∀ᶠ n in atTop, 0 < evaluate (X^i*a) (X^j*b) n := by
  have ha : realEval a 0 ≠ 0 := h.elim (fun p => ne_of_gt p.1) (fun p => ne_of_lt p.1)
  have hb : realEval b 0 ≠ 0 := h.elim (fun p => ne_of_gt p.2) (fun p => ne_of_lt p.2)
  filter_upwards [eventual_order_of_factor a i ha, eventual_order_of_factor b j hb] with n hp hq
  simpa only [evaluate, div_pos_iff, hp.1, hp.2, hq.1, hq.2] using h

theorem eventual_neg_factored (a b : ℚ[X]) (i j : ℕ)
    (h : (0 < realEval a 0 ∧ realEval b 0 < 0) ∨ (realEval a 0 < 0 ∧ 0 < realEval b 0)) :
    ∀ᶠ n in atTop, evaluate (X^i*a) (X^j*b) n < 0 := by
  have ha : realEval a 0 ≠ 0 := h.elim (fun p => ne_of_gt p.1) (fun p => ne_of_lt p.1)
  have hb : realEval b 0 ≠ 0 := h.elim (fun p => ne_of_lt p.2) (fun p => ne_of_gt p.2)
  filter_upwards [eventual_order_of_factor a i ha, eventual_order_of_factor b j hb] with n hp hq
  simpa only [evaluate, div_neg_iff, hp.1, hp.2, hq.1, hq.2] using h

#print axioms expression_sampling
#print axioms normalized_value
#print axioms normalization_preserves_hyperreal
#print axioms eventual_pos_factored
#print axioms eventual_neg_factored

end Ordinatics.ReceiptProof
