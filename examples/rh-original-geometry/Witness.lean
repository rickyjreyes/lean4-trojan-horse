/- Optional exact-upstream driver. Run against the preserved original archive.
    This file is not part of the local Lean fixture build. No kernel replay of
    this driver is claimed until an isolated upstream execution is recorded. -/
import Formalism.LocalToGlobal.LatticeGeometry.Inhabited
import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.NotGeoClFalse

open Formalism.BasicNotions Formalism.MainNotions Formalism.L2.DIV Formalism.L2.Geo
open GlobalTheory.Mem.Top.Bl NumberField

namespace TrojanRHOriginal

/-- The `anyGeometry` closure imposes no predicate on its inputs. -/
theorem geometry_closure_universal {D : D7} {J : Formalism.L2.Pj.Core D} {X : DivX D} :
    geoCl anyGeometry D J X :=
  geoCl_of (Γ := anyGeometry) True.intro

/-- An effective cone of ordinary Weil divisors is pointed. The exact upstream
    surrogate fails that stronger contract on a nonzero vector. This is not a
    contradiction in DV.Geo, which does not require pointed effectivity. -/
theorem effectivity_not_pointed (F : Type) [Field F] [NumberField F] [StarRing F] :
    ¬ (∀ d : (geoDegenerate F Unit).Dv 2,
      (geoDegenerate F Unit).Eff 2 d →
      (geoDegenerate F Unit).Eff 2 (-d) → d = 0) := by
  intro h
  let d : (geoDegenerate F Unit).Dv 2 := fun _ _ => (1 : ℤ)
  have hd : d = 0 := h d True.intro True.intro
  have h1 := congrFun (congrFun hd ()) (0 : Fin 2)
  change (1 : ℤ) = 0 at h1
  exact (by decide : ¬ ((1 : ℤ) = 0)) h1

/-- The sections predicate is independent of the divisor. -/
theorem sections_are_top (F : Type) [Field F] [NumberField F] [StarRing F]
    (N : ℕ) (d : (geoDegenerate F Unit).Dv N) :
    (geoDegenerate F Unit).H0 N d = ⊤ := rfl

/-- Zero-degree cohomology dimension is reported as zero, although sections
    are a one-dimensional vector space over the base field. -/
theorem degree_zero_dimension_gap (F : Type) [Field F] [NumberField F] [StarRing F]
    (N : ℕ) (d : (geoDegenerate F Unit).Dv N) :
    (geoDegenerate F Unit).hdim N 0 d ≠ Module.finrank F ((geoDegenerate F Unit).H0 N d) := by
  change (0 : ℕ) ≠ Module.finrank F (⊤ : Submodule F F)
  simp

#print axioms geometry_closure_universal
#print axioms effectivity_not_pointed
#print axioms sections_are_top
#print axioms degree_zero_dimension_gap

end TrojanRHOriginal
