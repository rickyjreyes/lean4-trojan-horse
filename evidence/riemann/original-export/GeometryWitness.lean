import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.NotLamAreShift
import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.NotGeoClFalse
import Formalism.LocalToGlobal.LatticeGeometry.Inhabited

namespace RHAudit
open Formalism.BasicNotions Formalism.MainNotions
open GlobalTheory.Mem.Top.Bl GlobalTheory.ShFam.Pad

/-- The surface-record update supplies explicit empty indexing types. -/
def emptySurfaces : SurfSt :=
  ⟨Empty, Empty.elim, Empty.elim, Empty, Empty.elim⟩

/-- This is a construction on every seed. It does not assume a bad input. -/
theorem emptySurfaces_separate (D : D7) (J : Formalism.L2.Pj.Core D) (seed : DivX D) :
    ∃ X : DivX D, anyGeometry D J X ∧ geoCl anyGeometry D J X ∧
      ¬ HasTrueSurf X ∧ ∀ Q, ¬ geoOf Q D J X := by
  let X := emptySurfaces.put seed
  have hbad : ¬ HasTrueSurf X := by
    intro h
    have eqt : Empty = Surf := congrArg SurfSt.Surf h
    exact (inferInstance : Nonempty Surf).elim (fun s => Empty.elim (eqt.symm ▸ s))
  exact ⟨X, True.intro, GeoCl.base True.intro, hbad, fun _ h => hbad h.2⟩

/-- Independent pointwise agreement of the actual constants on the model's sole point. -/
theorem unequal_constants_accepted :
    let G := Formalism.L2.Geo.geoDegenerate ℚ Unit
    let σ : ℚ →+* ℂ := Rat.castHom ℂ
    let pts : Set (G.pts 1 σ) := Set.univ
    G.agreeOn 1 σ 0 (0 : ℂ) (1 : ℂ) pts ∧
      ¬ Set.EqOn (fun _ : G.pts 1 σ => (0 : ℂ)) (fun _ => (1 : ℂ)) pts := by
  dsimp only
  refine ⟨True.intro, ?_⟩
  intro h
  exact zero_ne_one (h (x := PUnit.unit) (Set.mem_univ _))

#print axioms emptySurfaces_separate
#print axioms unequal_constants_accepted
end RHAudit
