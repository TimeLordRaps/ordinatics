# Changelog

## 0.4.0 - 2026-12-20

### Added to Python

- Exact left ordinal quotient and remainder, and natural powers for finite exponents.
- Less-or-equal, inequality, disjunction and implication in bounded formulas.

- Capture-avoiding substitution for bounded formulas, including binder shadowing and alpha-renaming.
- Ordinary ordinal powers over the supported finite-degree domain; out-of-domain powers fail explicitly.
- Recursive Cantor normal form for finite omega towers, epsilon-indexed ordinals, and fundamental sequences.
- Typed hierarchy, scale, and hypernatural-horizon indices; exact rational-germ standard parts, polynomial derivatives, and right-endpoint sums.
- Checkable receipts preserve undefined points through cancellation. The separate Mathlib proof lane checks receipts, not the Python implementation.

### Migration from 0.3.0

- Transfinite orbit calls require an explicit limit rule and propagate callback failures. See docs/api.md for migration details.

### Compatibility and limits

- Existing shifted fundamental sequences keep their indexing; Hardy has a separate convention.
- The rational-germ layer is not a full hyperreal, surreal, or transfer implementation. Its typed indices have explicit bounds and no implicit cross-kind conversions.
- The date marks candidate preparation, not publication. Hosted qualification and release remain separate.


- `ordinatics.fundamental`: Hardy-indexed fundamental sequences and the Hardy hierarchy below `omega**omega`, with an explicit step budget and `HardyBudgetError`; lazily exported.
- Tests: exact exponent-axis checks of `rational_power_image` (needs the `scientific` extra), a bounded-grid property test of the rank order of the omegas, and a differential test of the Hardy descent.
- Docs: `docs/exponent_axis_and_rank_order.md` records checked claims separately from owner statements and open items.
- Lean 4 transfinite declarations in `lean4/`: `Ordinatics.Transfinite`, a structure over an abstract forming substrate bundling the ordinal limit, successor and application with five clauses, including the declared position of a deriver at the limit. `Ordinatics.Satisfiable` exhibits a two-chain model, so instantiating the structure is a consistent assumption rather than an empty one.
- Lean conformance job: the pinned toolchain is installed from a digest-checked Elan release, the library is built, and `Probe.lean` reports each claim-bearing declaration's axiom dependencies. The job gates on a constructed model, no `Classical.choice`, and no admissions.
- Both Lean proof lanes are in the repository/source archive, not the wheel or Python sdist.
- `Ordinatics.Independence`: `Laws`, the four substrate laws of `Transfinite` with the deriver removed, and `Transfinite.toLaws` showing that is all of the deriver-free content. `TwoChainModel.deriver_position_not_derivable` proves `deriverAtLimit` is independent of those laws: one substrate satisfies them with the deriver named as the limit and with it named as ground, so the position cannot be derived from them and must be declared.
- `Ordinatics.ReachableLimitModel`: a second model in which `limitIsLimit` has a satisfiable antecedent, so the least-upper-bound clause is proved rather than discharged vacuously as it is in `TwoChainModel`.
- The Lean conformance gate pins the probe's line count and checks the independence and non-vacuous-model reports, so a dropped `#print axioms` line fails the job.
- `Transfinite.apply_is_free`: no law of the structure mentions `apply`, so given any instance, every function whatever is the application of an instance with the same limit and successor. `Transfinite.withApply` rebuilds an instance around a new application and elaborates only because the proof fields transport, which is the kernel's version of the observation rather than a reading of the law list. `apply_is_a_free_factor` completes the splitting: instances agreeing on `limit` and `succ` differ by nothing but an application, so an instance is a constrained part and a free function carried alongside.
- `TwoChainModel.only_apply_is_unconstrained` separates the three data fields at one substrate: every function is some instance's `apply`, no instance has `id` for its `succ` (`succExtends` forbids it), and none has `ground` for its `limit` (`limitNotFinite` at `n = 0` forbids it). Both axiom-free claims and the refutations are reported by `Probe.lean` and pinned by the conformance gate.
- The count of laws mentioning a symbol is the cheap predictor: a field no clause names cannot be constrained by the clauses, and settling it needs no model. `deriverAtLimit` mentions the deriver and its independence cost a model and a second naming; `apply` is named by nothing and its freedom costs neither. The structure docstring and the `Ordinatics.Independence` header said `apply` was unconstrained; they now point at the proof, and the header's claim that the four laws "constrain them" is corrected to name the two fields they actually constrain.
- **Stating the deriver's position at the top relation is not a weakening — it
  is a different clause.** `Ordinatics.WeakPosition` adds `TransfiniteWeak`,
  which is `Transfinite` with `deriverAtLimit : Simulation deriver limit` in
  place of `deriver = limit`, and `position_readings_are_incomparable` shows
  neither implies the other at substrates where every law holds:
  `ThreeChainModel` has the deriver simulating the limit while being a different
  Form, and `EmptySimulationModel` has the deriver *equal* to the limit while
  nothing simulates anything. `Simulation` is a parameter carrying no laws, so
  there is nothing to make either statement follow from the other.
- **And what the weak clause would cost is now priced exactly.**
  `weak_position_buys_exactly_one_consequence`: of the two consequences
  `Transfinite` draws from the position, `deriverNotFinite` is recovered from
  transitivity of `Simulation` alone (`TransfiniteWeak.notFiniteOfTransitive`,
  axiom-free), and transitivity really is the price —
  `ThreeChainModel.simulation_is_not_transitive` proves the substrate must deny
  it, since ground simulates the deriver and the deriver simulates the limit.
  `deriverDerivedByPath` is not recovered at all, not even at `TwoClassModel`
  where `Simulation` is *proved* to be an equivalence identifying the deriver
  with the limit: that consequence speaks `Congruent`, and no clause of the
  interface relates the two relations.
- Hypermath's `L3_ordinatics.hm` records this divergence and calls the
  mechanized `Eq` faithful and `Simulation` "the weaker thing". The first half
  stands; the second is corrected to incomparable, in the source note and here.
- **And the same pricing run against hypermath's own clauses says it cannot
  afford the weak reading either.** That note went on to claim hypermath may
  state the position at its top relation because it closes that relation and
  ties it to the one below, so both costs are paid there. Only the tie is:
  hypermath's `WeakPositionPrice.the_weak_position_is_unaffordable_here` shows
  the bridge is one of its clauses while transitivity of the top relation, and
  symmetry and transitivity of the one below, are each refuted by a model of all
  of them. So the consequences are lost on both sides of the edge, and this
  interface is not the poorer one. Corrected in the source note.
- Documented a Windows-only build trap in `AGENTS.md` §3: a stray
  `lean4/.lake/build/lib/lean/` tree from an older Lake layout answers to
  `Lean/` on a case-insensitive filesystem and captures the core `Lean`
  namespace for anyone who puts this directory on `LEAN_PATH`. Hypermath does,
  and its `import Lean.Elab.Tactic.Omega` then fails with an error naming a
  toolchain module that exists. `lake build` here does not create the directory
  and does not recreate it once removed.

## 0.3.0 - 2026-09-18

- Ordinal calculus and transfinite dynamical systems: difference operators, ordinal derivatives, Veblen hierarchy enumeration, discrete orbits, and limit-stage fixed points formalized in the accompanying mathematical paper (Section 8).
- Grounding of the superintelligence mission statement: discovering definably complete representations capable of handling hypercomputation-like oracle classes expected of superintelligences via stratified transfinite ordinal ladders.
- Test skip rubric disclosure: established mandatory 8-category test skip classification across internal checks to prevent skip slippage.
- Automated release publication: bundled paper PDF with reproducible wheels and manifests for automated Zenodo ingestion and DOI minting.

## 0.2.0 - 2026-09-17

- Ordinal calculus: difference operators, ordinal derivatives, and Veblen hierarchy enumeration.
- Transfinite dynamical systems: ordinal transformations, discrete orbits, and transfinite limit-stage fixed points.
- Production release infrastructure: reproducible multi-platform build manifests, boundary audits, and OIDC Trusted Publishing.

## 0.1.0 - 2026-09-07

Initial release:

- Exact ordinary and natural ordinal operations below `omega**omega`.
- Explicit conversion between ordinal coefficient representations and SymPy polynomials.
- Rational-function normalization, exact specialization, wrap, and a coherent rational-power image.
- Typed finite formula trees, ordinal language ranks, and bounded satisfaction with explicit errors and execution budgets.
- NumPy, SciPy, and SymPy examples.
- The associated mathematical paper and its editable source.
