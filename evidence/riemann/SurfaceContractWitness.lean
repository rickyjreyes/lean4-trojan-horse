/-
Run only against the pinned, fully built original RH project.
This is a proposed Lean replay of the source-level contract separation;
it has NOT been elaborated in the current audit environment.
-/
import Development.AbelianVarietyTheory.Proofs.FoundationProofs.ExistsProvisionalDivX
import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.SecondChernDegreeVanishesTrueSurfaces

open Formalism.BasicNotions NumberField
open GlobalTheory.ProvisionalDivX
open GlobalTheory.ShFam.Pad

namespace TrojanAudit.OriginalRH

theorem empty_surface_not_HasTrueSurf {D : D7} (X : DivX D)
    (he : IsEmpty X.Surf) : ¬ HasTrueSurf X := by
  intro h
  have eq : X.Surf = Surf := congrArg SurfSt.Surf h
  obtain ⟨s⟩ := (inferInstance : Nonempty Surf)
  letI := he
  exact isEmptyElim (eq.symm ▸ s : X.Surf)

-- A property of the actual constructor, not a replacement definition.
theorem provisionalDivX_no_true_surface (D : D7) (G : DV.Geo D.what₂.LL) (Y : G.Var)
    (jc : ∀ (p : ℕ) [Fact p.Prime], DV.KW p →+* ℂ)
    (M : ∀ (p : ℕ) [Fact p.Prime] (r : ℕ),
      DV.Mdl D p (max r 2) (DV.rkOf (DV.PsiOf D (jc p)) (max r 2) 1))
    (F : ∀ j, MjForm D j) :
    ¬ HasTrueSurf (GlobalTheory.provisionalDivX D G Y jc M F) := by
  apply empty_surface_not_HasTrueSurf
  change IsEmpty Empty
  infer_instance

end TrojanAudit.OriginalRH
