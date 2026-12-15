import Development.AutomorphicArithmetic.ThetaCorrespondence.ThetaPairLifts.ThirdPlaceSeries.TopPlug
import Formalism.PeriodIntegrals.OrbitalBoundsConclusion.MinkowskiQ

open Formalism.BasicNotions Formalism.MainNotions Formalism.HC GlobalTheory.EX UpperTheory.Top

-- Source-derived replay target for the original archive. No replacement definitions.
theorem audit_family_member {N DR} (h : GlobalTheory.Fc.HypsAlt N DR)
    (hm : MinkDiv) (ψ : PChar) (hw : VWinAt ψ 401) :
    ∃ ε : ℝ, 0 < ε ∧ ∃ Fm : FamP ε, h.𝒜 Fm := by
  obtain ⟨ε, hε, chooseFamily⟩ :=
    h.hEx hm (3 / 2) (GChi ψ) (by norm_num) (supplyChi ψ hw)
  obtain ⟨Fm, _, _, _, hFm, _⟩ :=
    chooseFamily ε hε le_rfl ⟨0, fun _ => 0, fun _ => 0, fun _ => 0⟩
  exact ⟨ε, hε, Fm, hFm.1.1⟩

theorem audit_family_of_win {N DR} (h : GlobalTheory.Fc.HypsAlt N DR) (hw : VWin) :
    ∃ ε : ℝ, 0 < ε ∧ ∃ Fm : FamP ε, h.𝒜 Fm :=
  audit_family_member h minkowski_bound_rat (PChar.of (1 : DirichletCharacter ℂ 1)) (hw _)

#print axioms audit_family_of_win
