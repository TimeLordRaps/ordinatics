-- Ordinatics.Probe
-- Not part of the library, and not built by `lake build`. This is a CI probe.
--
--   lake env lean Probe.lean
--
-- It reports the axiom dependencies of the declarations that carry this
-- library's claims, so that an admission introduced later is visible in the
-- report instead of silent in a warning.
--
-- The models are constructed, not assumed, so instantiating `Transfinite` is a
-- consistent assumption rather than an empty one, and the results about them
-- report the Lean core axioms their construction reaches. `Classical.choice` is
-- not among them, and neither is `sorryAx`. The consequences in
-- `Ordinatics.Transfinite` are parameterised over an assumed structure and take
-- it as an argument, so they depend on no axioms at all.
--
-- `deriver_position_not_derivable` is the one to watch. It is the formal content
-- of the claim that the deriver's position is declared rather than derived, and
-- the whole design rests on that claim being true rather than merely asserted.
--
-- `only_apply_is_unconstrained` is the companion claim about the three data
-- fields. If a later clause starts constraining `apply`, its first conjunct
-- stops being provable and `Transfinite.withApply` stops elaborating, so the
-- report goes red rather than the design going quietly stale.

import Ordinatics

#print axioms Ordinatics.TwoChainModel.transfinite_is_satisfiable
#print axioms Ordinatics.Transfinite.deriverNotFinite
#print axioms Ordinatics.Transfinite.deriverDerivedByPath
#print axioms Ordinatics.Transfinite.deriverIsLeastUpperBound
#print axioms Ordinatics.Transfinite.deriverExtends
#print axioms Ordinatics.Transfinite.groundNotDeriver
#print axioms Ordinatics.ReachableLimitModel.transfinite_is_satisfiable_nonvacuously
#print axioms Ordinatics.ReachableLimitModel.limit_is_upper_bound
#print axioms Ordinatics.ReachableLimitModel.upper_bound_is_limit
#print axioms Ordinatics.Transfinite.toLaws
#print axioms Ordinatics.TwoChainModel.laws_hold
#print axioms Ordinatics.TwoChainModel.no_transfinite_at_ground
#print axioms Ordinatics.TwoChainModel.deriver_position_not_derivable
#print axioms Ordinatics.Transfinite.apply_is_free
#print axioms Ordinatics.Transfinite.apply_is_a_free_factor
#print axioms Ordinatics.TwoChainModel.only_apply_is_unconstrained
#print axioms Ordinatics.TransfiniteWeak.notFiniteOfTransitive
#print axioms Ordinatics.ThreeChainModel.simulation_is_not_transitive
#print axioms Ordinatics.TwoClassModel.simulation_is_an_equivalence
#print axioms Ordinatics.position_readings_are_incomparable
#print axioms Ordinatics.weak_position_buys_exactly_one_consequence
