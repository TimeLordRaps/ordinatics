import Mathlib.Analysis.Real.Hyperreal
import Mathlib.Algebra.Polynomial.FieldDivision
import Mathlib.Topology.Algebra.Polynomial
import Mathlib.FieldTheory.RatFunc.Basic
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp

open Filter Polynomial Topology
open scoped Polynomial
open Hyperreal

namespace Ordinatics.HyperrealBridge

/-- Index zero is ignored by the cofinite filter. For n > 0 this is exactly 1/n. -/
noncomputable def stage (n : ℕ) : ℝ := (n : ℝ)⁻¹

noncomputable def realEval (p : ℚ[X]) (x : ℝ) : ℝ :=
  p.eval₂ (Rat.castHom ℝ) x

noncomputable def evaluate (p : ℚ[X]) (q : ℚ[X]) (n : ℕ) : ℝ :=
  realEval p (stage n) / realEval q (stage n)

noncomputable def atEps : ℚ[X] →+* ℝ* :=
  Polynomial.eval₂RingHom (Rat.castHom ℝ*) Hyperreal.epsilon

noncomputable def interpret (p q : ℚ[X]) : ℝ* := atEps p / atEps q

theorem stage_tendsto : Tendsto stage atTop (𝓝 0) := by
  exact tendsto_inv_atTop_zero.comp (tendsto_natCast_atTop_atTop (R := ℝ))

theorem stage_eventually_pos : ∀ᶠ n in atTop, 0 < stage n := by
  filter_upwards [eventually_ge_atTop (1 : ℕ)] with n hn
  exact inv_pos.mpr (Nat.cast_pos.mpr (show 0 < n from hn))

theorem eval_tendsto (p : ℚ[X]) :
    Tendsto (fun n => realEval p (stage n)) atTop (𝓝 (realEval p 0)) := by
  exact ((p.continuous_eval₂ (Rat.castHom ℝ)).continuousAt.tendsto).comp stage_tendsto

theorem factor_at_zero (p : ℚ[X]) (hp : p ≠ 0) :
    ∃ k : ℕ, ∃ a : ℚ[X], p = X ^ k * a ∧ realEval a 0 ≠ 0 := by
  obtain ⟨a, ha, hnd⟩ := p.exists_eq_pow_rootMultiplicity_mul_and_not_dvd hp 0
  have hzero : a.eval 0 ≠ 0 := by
    intro h
    apply hnd
    exact (Polynomial.dvd_iff_isRoot (a := (0 : ℚ))).mpr h
  refine ⟨p.rootMultiplicity 0, a, ?_, ?_⟩
  · simpa using ha
  · rw [realEval, Polynomial.eval₂_at_zero, Polynomial.coeff_zero_eq_eval_zero]
    change ((a.eval 0 : ℚ) : ℝ) ≠ 0
    exact_mod_cast hzero

theorem eventual_order_of_factor (a : ℚ[X]) (k : ℕ) (ha0 : realEval a 0 ≠ 0) :
    ∀ᶠ n in atTop,
      (0 < realEval (X ^ k * a) (stage n) ↔ 0 < realEval a 0) ∧
      (realEval (X ^ k * a) (stage n) < 0 ↔ realEval a 0 < 0) := by
  rcases lt_trichotomy (realEval a 0) 0 with h | h | h
  · filter_upwards [stage_eventually_pos, (eval_tendsto a).eventually (gt_mem_nhds h)] with n hn ha
    rw [show realEval (X ^ k * a) (stage n) = stage n ^ k * realEval a (stage n) by simp [realEval]]
    have hprod := mul_neg_of_pos_of_neg (pow_pos hn k) ha
    exact ⟨iff_of_false (not_lt_of_ge hprod.le) (not_lt_of_ge h.le), iff_of_true hprod h⟩
  · exact (ha0 h).elim
  · filter_upwards [stage_eventually_pos, (eval_tendsto a).eventually (lt_mem_nhds h)] with n hn ha
    rw [show realEval (X ^ k * a) (stage n) = stage n ^ k * realEval a (stage n) by simp [realEval]]
    have hprod := mul_pos (pow_pos hn k) ha
    exact ⟨iff_of_true hprod h, iff_of_false (not_lt_of_ge hprod.le) (not_lt_of_ge h.le)⟩

/-- The first nonzero coefficient controls sign at positive reciprocal stages. -/
theorem eventual_ne_zero (p : ℚ[X]) (hp : p ≠ 0) :
    ∀ᶠ n in atTop, realEval p (stage n) ≠ 0 := by
  obtain ⟨k, a, rfl, ha⟩ := factor_at_zero p hp
  filter_upwards [eventual_order_of_factor a k ha] with n h
  rcases lt_or_gt_of_ne ha with hn | hn
  · exact ne_of_lt (h.2.mpr hn)
  · exact ne_of_gt (h.1.mpr hn)

theorem atEps_eq_ofSeq (p : ℚ[X]) :
    atEps p = Hyperreal.ofSeq (fun n => realEval p (stage n)) := by
  let seq : (ℕ → ℝ) →+* ℝ* :=
    { toFun := Hyperreal.ofSeq
      map_zero' := rfl
      map_one' := rfl
      map_add' := fun _ _ => rfl
      map_mul' := fun _ _ => rfl }
  have hc (c : ℚ) : seq (fun _ => (c : ℝ)) = (c : ℝ*) := by
    change Hyperreal.coeRingHom.toRingHom (c : ℝ) = (c : ℝ*)
    exact map_ratCast _ c
  have ht : seq stage = Hyperreal.epsilon := rfl
  change atEps p = seq (fun n => realEval p (stage n))
  induction p using Polynomial.induction_on' with
  | add p q hp hq =>
    rw [map_add, hp, hq, ← map_add]
    congr 1
    funext n
    simp [realEval, Pi.add_apply]
  | monomial k c =>
    have he : (fun n => realEval (monomial k c) (stage n)) = (fun _ => (c : ℝ)) * stage ^ k := by
      funext n
      simp [realEval, Pi.mul_apply, Pi.pow_apply]
    rw [he, map_mul, map_pow, hc, ht]
    simp [atEps]

theorem interpret_eq_ofSeq (p q : ℚ[X]) :
    interpret p q = Hyperreal.ofSeq (evaluate p q) := by
  simp only [interpret, atEps_eq_ofSeq]
  rfl

theorem atEps_ne_zero (p : ℚ[X]) (hp : p ≠ 0) : atEps p ≠ 0 := by
  rw [atEps_eq_ofSeq]
  change ¬ ((↑(fun n => realEval p (stage n)) : Germ (hyperfilter ℕ : Filter ℕ) ℝ) = ↑(fun _ : ℕ => (0 : ℝ)))
  rw [Germ.coe_eq]
  exact fun h => (h.and ((eventual_ne_zero p hp).filter_mono Nat.hyperfilter_le_atTop)).exists.elim
    (fun _ ⟨hz, hn⟩ => hn hz)

theorem atEps_injective : Function.Injective atEps := by
  intro p q h
  by_contra hne
  exact atEps_ne_zero (p - q) (sub_ne_zero.mpr hne) (by simp [h])

/-- The abstract fraction field embedding, not a finite-stage evaluation at a pole. -/
noncomputable def embed : RatFunc ℚ →+* ℝ* :=
  IsFractionRing.lift atEps_injective

theorem embed_injective : Function.Injective embed := embed.injective

theorem embed_fraction (p q : ℚ[X]) :
    embed (algebraMap ℚ[X] (RatFunc ℚ) p / algebraMap ℚ[X] (RatFunc ℚ) q) =
      Hyperreal.ofSeq (evaluate p q) := by
  calc
    _ = embed (algebraMap ℚ[X] (RatFunc ℚ) p) / embed (algebraMap ℚ[X] (RatFunc ℚ) q) :=
      map_div₀ embed _ _
    _ = ofSeq (evaluate p q) := by
      simp only [embed, IsFractionRing.lift_algebraMap]
      exact interpret_eq_ofSeq p q

private theorem eventual_positive_or_not (p : ℚ[X]) :
    (∀ᶠ n in atTop, 0 < realEval p (stage n)) ∨
    (∀ᶠ n in atTop, ¬ 0 < realEval p (stage n)) := by
  by_cases hp : p = 0
  · right
    simp [hp, realEval]
  obtain ⟨k, a, rfl, ha⟩ := factor_at_zero p hp
  by_cases ha' : 0 < realEval a 0
  · exact Or.inl ((eventual_order_of_factor a k ha).mono (fun _ h => h.1.mpr ha'))
  · exact Or.inr ((eventual_order_of_factor a k ha).mono (fun _ h h' => ha' (h.1.mp h')))

private theorem comparison_cross (p q r s : ℚ[X]) (hq : q ≠ 0) (hs : s ≠ 0) :
    ∀ᶠ n in atTop, (evaluate p q n < evaluate r s n ↔
      0 < realEval ((r * q - p * s) * (q * s)) (stage n)) := by
  filter_upwards [eventual_ne_zero q hq, eventual_ne_zero s hs] with n hqn hsn
  have hd : evaluate r s n - evaluate p q n =
      (realEval r (stage n) * realEval q (stage n) -
        realEval p (stage n) * realEval s (stage n)) /
        (realEval q (stage n) * realEval s (stage n)) := by
    unfold evaluate
    field_simp [hqn, hsn]
  rw [← sub_pos, hd, div_pos_iff]
  simp only [realEval, Polynomial.eval₂_mul, Polynomial.eval₂_sub, mul_pos_iff]

theorem compare_eventually (p q r s : ℚ[X]) (hq : q ≠ 0) (hs : s ≠ 0) :
    (interpret p q < interpret r s ↔ ∀ᶠ n in atTop, evaluate p q n < evaluate r s n) := by
  let cross : ℚ[X] := (r * q - p * s) * (q * s)
  have hn : ∀ᶠ n in atTop, (evaluate p q n < evaluate r s n ↔ 0 < realEval cross (stage n)) :=
    comparison_cross p q r s hq hs
  rw [interpret_eq_ofSeq, interpret_eq_ofSeq, Hyperreal.ofSeq_lt_ofSeq]
  constructor
  · intro h
    rcases eventual_positive_or_not cross with hpos | hneg
    · exact (hn.and hpos).mono (fun _ ⟨hi, hp⟩ => hi.mpr hp)
    · have hnot := (hn.and hneg).mono (fun _ ⟨hi, hp⟩ h' => hp (hi.mp h'))
      exact ((h.and (hnot.filter_mono Nat.hyperfilter_le_atTop)).exists.elim
        fun _ ⟨hab, hnab⟩ => hnab hab).elim
  · exact fun h => h.filter_mono Nat.hyperfilter_le_atTop

/-- Standard part when the denominator's constant term is nonzero. -/
theorem stdPart_regular (p q : ℚ[X]) (hq : realEval q 0 ≠ 0) :
    ArchimedeanClass.stdPart (interpret p q) = realEval p 0 / realEval q 0 := by
  rw [interpret_eq_ofSeq]
  apply Hyperreal.stdPart_of_tendsto
  rw [Hyperreal.tendsto_ofSeq]
  exact (((eval_tendsto p).div (eval_tendsto q) hq).mono_left Nat.hyperfilter_le_atTop)

/-- Cancel only common X powers. A remaining positive power has standard part zero. -/
theorem stdPart_factored (p q a b : ℚ[X]) (i j : ℕ)
    (hp : p = X ^ i * a) (hq : q = X ^ j * b)
    (hb : realEval b 0 ≠ 0) (hji : j ≤ i) :
    ArchimedeanClass.stdPart (interpret p q) =
      if i = j then realEval a 0 / realEval b 0 else 0 := by
  have he : interpret p q = interpret (X ^ (i - j) * a) b := by
    rw [hp, hq, interpret, interpret, map_mul, map_mul, map_mul, map_pow, map_pow, map_pow]
    have heps : atEps (X : ℚ[X]) = Hyperreal.epsilon := by simp [atEps]
    rw [heps]
    have hpow : Hyperreal.epsilon ^ i = Hyperreal.epsilon ^ (i - j) * Hyperreal.epsilon ^ j := by
      rw [← pow_add, Nat.sub_add_cancel hji]
    rw [hpow]
    have hb' : atEps b ≠ 0 := atEps_ne_zero b (by intro hz; apply hb; simp [hz, realEval])
    field_simp [Hyperreal.epsilon_ne_zero, hb']
  rw [he, stdPart_regular _ _ hb]
  by_cases h : i = j
  · simp [h]
  · have hpos : i - j ≠ 0 := by omega
    simp [h, realEval, hpos]

/-- A residual denominator power is unbounded. Mathlib's total standard-part
function alone is not a finiteness test; Ordinatics rejects this case. -/
theorem pole_factored (p q a b : ℚ[X]) (i j : ℕ)
    (hp : p = X ^ i * a) (hq : q = X ^ j * b)
    (ha : realEval a 0 ≠ 0) (hb : realEval b 0 ≠ 0) (hij : i < j) :
    ArchimedeanClass.mk (interpret p q) < 0 := by
  have ha' : atEps a ≠ 0 := atEps_ne_zero a (by intro hz; apply ha; simp [hz, realEval])
  have he : (interpret p q)⁻¹ = interpret (X ^ (j - i) * b) a := by
    rw [hp, hq, interpret, interpret, map_mul, map_mul, map_mul, map_pow, map_pow, map_pow]
    have heps : atEps (X : ℚ[X]) = Hyperreal.epsilon := by simp [atEps]
    rw [heps, inv_div]
    have hpow : Hyperreal.epsilon ^ j = Hyperreal.epsilon ^ (j - i) * Hyperreal.epsilon ^ i := by
      rw [← pow_add, Nat.sub_add_cancel hij.le]
    rw [hpow]
    field_simp [Hyperreal.epsilon_ne_zero, ha']
  have hconst : realEval (X ^ (j - i) * b) 0 = 0 := by
    simp [realEval, (show j - i ≠ 0 by omega)]
  have ht : Germ.Tendsto (interpret (X ^ (j - i) * b) a) (𝓝 0) := by
    rw [interpret_eq_ofSeq, Hyperreal.tendsto_ofSeq]
    have h := ((eval_tendsto (X ^ (j - i) * b)).div (eval_tendsto a) ha).mono_left Nat.hyperfilter_le_atTop
    change Tendsto (evaluate (X ^ (j - i) * b) a) _ _ at h
    simpa only [hconst, zero_div] using h
  have hpos := Hyperreal.archimedeanClassMk_pos_of_tendsto ht
  rw [← he] at hpos
  have hb' : atEps b ≠ 0 := atEps_ne_zero b (by intro hz; apply hb; simp [hz, realEval])
  have hn : interpret p q ≠ 0 := by
    rw [hp, hq, interpret, map_mul, map_mul, map_pow, map_pow]
    have hx : atEps (X : ℚ[X]) ≠ 0 := atEps_ne_zero X X_ne_zero
    exact div_ne_zero (mul_ne_zero (pow_ne_zero _ hx) ha') (mul_ne_zero (pow_ne_zero _ hx) hb')
  by_contra! hz
  have hsum : ArchimedeanClass.mk (interpret p q) + ArchimedeanClass.mk ((interpret p q)⁻¹) = 0 := by
    rw [← ArchimedeanClass.mk_mul, mul_inv_cancel₀ hn, ArchimedeanClass.mk_one]
  exact (lt_irrefl (0 : ArchimedeanClass ℝ*)) (calc
    0 < ArchimedeanClass.mk ((interpret p q)⁻¹) := hpos
    _ ≤ ArchimedeanClass.mk (interpret p q) + ArchimedeanClass.mk ((interpret p q)⁻¹) :=
      le_add_of_nonneg_left hz
    _ = 0 := hsum)

private theorem trailing_factor (p : ℚ[X]) (hp : p ≠ 0) :
    ∃ a : ℚ[X], p = X ^ p.natTrailingDegree * a ∧ realEval a 0 = (p.trailingCoeff : ℝ) := by
  obtain ⟨a, h, _⟩ := p.exists_eq_pow_rootMultiplicity_mul_and_not_dvd hp 0
  rw [Polynomial.rootMultiplicity_eq_natTrailingDegree'] at h
  have h' : p = X ^ p.natTrailingDegree * a := by simpa using h
  refine ⟨a, h', ?_⟩
  have hc := congrArg (fun z : ℚ[X] => z.coeff p.natTrailingDegree) h'
  have hc' : p.trailingCoeff = a.coeff 0 := by
    change p.coeff p.natTrailingDegree = a.coeff 0
    exact hc.trans (by simpa only [Nat.zero_add] using
      (Polynomial.coeff_X_pow_mul a p.natTrailingDegree 0))
  simp [realEval, Polynomial.eval₂_at_zero, hc']

theorem eventually_pos_iff_trailingCoeff (p : ℚ[X]) :
    (∀ᶠ n in atTop, 0 < realEval p (stage n)) ↔ 0 < p.trailingCoeff := by
  by_cases hp : p = 0
  · subst p
    constructor
    · intro h
      obtain ⟨_, hu⟩ := h.exists
      simp [realEval] at hu
    · intro h
      simp at h
  obtain ⟨a, ha, hac⟩ := trailing_factor p hp
  have han : realEval a 0 ≠ 0 := by
    simpa [hac] using Polynomial.trailingCoeff_nonzero_iff_nonzero.mpr hp
  have hb := eventual_order_of_factor a p.natTrailingDegree han
  have hc : 0 < realEval a 0 ↔ 0 < p.trailingCoeff := by rw [hac]; exact_mod_cast Iff.rfl
  constructor
  · intro h
    have h' : ∀ᶠ n in atTop, 0 < realEval (X ^ p.natTrailingDegree * a) (stage n) := by
      exact h.mono (fun n hn => by rwa [← ha])
    obtain ⟨_, hi, hv⟩ := (hb.and h').exists
    exact hc.mp (hi.1.mp hv)
  · intro h
    exact hb.mono (fun n hi => by rw [ha]; exact hi.1.mpr (hc.mpr h))

/-- Polynomial form of the Python signed cross-product comparison. -/
theorem compare_from_coefficients (p q r s : ℚ[X]) (hq : q ≠ 0) (hs : s ≠ 0) :
    (interpret p q < interpret r s ↔ 0 < ((r * q - p * s) * (q * s)).trailingCoeff) := by
  rw [compare_eventually p q r s hq hs, ← eventually_pos_iff_trailingCoeff]
  have hc := comparison_cross p q r s hq hs
  exact ⟨fun h => (hc.and h).mono (fun _ ⟨hi, hv⟩ => hi.mp hv),
    fun h => (hc.and h).mono (fun _ ⟨hi, hv⟩ => hi.mpr hv)⟩

/-- This is the first-nonzero-coefficient computation used by Ordinatics.
The finite/infinite distinction is separate from Mathlib's total stdPart. -/
theorem coefficient_rule (p q : ℚ[X]) (hp : p ≠ 0) (hq : q ≠ 0) :
    (p.natTrailingDegree < q.natTrailingDegree →
      ArchimedeanClass.mk (interpret p q) < 0) ∧
    (q.natTrailingDegree ≤ p.natTrailingDegree →
      ArchimedeanClass.stdPart (interpret p q) =
        if p.natTrailingDegree = q.natTrailingDegree then
          (p.trailingCoeff : ℝ) / (q.trailingCoeff : ℝ)
        else 0) := by
  obtain ⟨a, ha, hac⟩ := trailing_factor p hp
  obtain ⟨b, hb, hbc⟩ := trailing_factor q hq
  have han : realEval a 0 ≠ 0 := by simpa [hac] using Polynomial.trailingCoeff_nonzero_iff_nonzero.mpr hp
  have hbn : realEval b 0 ≠ 0 := by simpa [hbc] using Polynomial.trailingCoeff_nonzero_iff_nonzero.mpr hq
  exact ⟨fun h => pole_factored p q a b _ _ ha hb han hbn h, fun h => by
    simpa [hac, hbc] using stdPart_factored p q a b _ _ ha hb hbn h⟩

@[simp] theorem standard_part_zero (q : ℚ[X]) : ArchimedeanClass.stdPart (interpret 0 q) = 0 := by
  simp [interpret]

/-- Fail closed on a finite-stage pole, even though Lean's division is total. -/
noncomputable def sample (p q : ℚ[X]) (n : ℕ) : Option ℝ :=
  if n = 0 ∨ realEval q (stage n) = 0 then none else some (evaluate p q n)

theorem sample_eventually (p q : ℚ[X]) (hq : q ≠ 0) :
    ∀ᶠ n in atTop, sample p q n = some (evaluate p q n) := by
  filter_upwards [eventually_ge_atTop (1 : ℕ), eventual_ne_zero q hq] with n hn hd
  simp [sample, show n ≠ 0 by omega, hd]


/-- Ascending coefficients and Horner evaluation mirror the Python boundary. -/
noncomputable def fromAscending : List ℚ → ℚ[X]
  | [] => 0
  | a :: as => C a + X * fromAscending as

def horner (x : ℚ) : List ℚ → ℚ
  | [] => 0
  | a :: as => horner x as * x + a

theorem eval_fromAscending (x : ℚ) (as : List ℚ) :
    (fromAscending as).eval x = horner x as := by
  induction as with
  | nil => simp [fromAscending, horner]
  | cons a as ih => simp [fromAscending, horner, ih, add_comm, mul_comm]

def sampleRat (p q : List ℚ) (n : ℕ) : Option ℚ :=
  let x := (n : ℚ)⁻¹
  if n = 0 ∨ horner x q = 0 then none else some (horner x p / horner x q)

theorem sample_agrees_with_horner (p q : List ℚ) (n : ℕ) :
    sample (fromAscending p) (fromAscending q) n = (sampleRat p q n).map ((↑) : ℚ → ℝ) := by
  have he (as : List ℚ) :
      realEval (fromAscending as) (stage n) = ((horner (n : ℚ)⁻¹ as : ℚ) : ℝ) := by
    have hs : stage n = Rat.castHom ℝ ((n : ℚ)⁻¹) := by simp [stage]
    rw [realEval, hs, Polynomial.eval₂_at_apply, eval_fromAscending]
    rfl
  by_cases hn : n = 0
  · simp [sample, sampleRat, hn]
  by_cases hq : horner (n : ℚ)⁻¹ q = 0
  · simp [sample, sampleRat, hn, hq, he]
  · have hr : ((horner (n : ℚ)⁻¹ q : ℚ) : ℝ) ≠ 0 := by exact_mod_cast hq
    simp [sample, sampleRat, hn, hq, hr, evaluate, he]


section Regression

-- Ordinary exact stage, point pole, and out-of-domain stage zero.
example : sampleRat [1, 2] [3] 2 = some (2 / 3) := by norm_num [sampleRat, horner]
example : sampleRat [1] [-1, 1] 1 = none := by norm_num [sampleRat, horner]
example : sampleRat [1] [1] 0 = none := by decide

-- Equal vanishing orders with a nonzero standard part.
example : ArchimedeanClass.stdPart (interpret (X ^ 2 * C 3) (X ^ 2 * C 2)) =
    (3 / 2 : ℝ) := by
  have h := stdPart_factored (X ^ 2 * C 3) (X ^ 2 * C 2) (C 3) (C 2) 2 2 rfl rfl
    (by norm_num [realEval]) (by decide)
  simpa [realEval] using h

-- The sign and order here are not tests at a chosen finite value of epsilon.
example : 0 < interpret X 1 := by
  simp [interpret, atEps]

-- The unbounded case may not be interpreted as a finite standard part of zero.
example : ArchimedeanClass.mk (interpret 1 X) < 0 := by
  have h := pole_factored (1 : ℚ[X]) X 1 1 0 1 (by simp) (by simp)
    (by simp [realEval]) (by simp [realEval]) (by decide)
  exact h

end Regression

#print axioms embed_injective
#print axioms embed_fraction
#print axioms compare_eventually
#print axioms compare_from_coefficients
#print axioms coefficient_rule
#print axioms sample_agrees_with_horner

end Ordinatics.HyperrealBridge
