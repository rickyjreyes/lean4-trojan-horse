/- Exact-upstream witness; requires the original archive's compiled imports.
   Not claimed to have been independently kernel-checked. -/
import Development.AutomorphicArithmetic.ThetaCorrespondence.ThetaPairLifts.ThirdPlaceSeries.ArchimedeanLocalLanglandsCompatibility

open Formalism.BasicNotions Formalism.L2 GlobalTheory.HeightCounting

namespace TrojanRHOriginal

theorem lp_without_comparison (hL : UpperTheory.Zero.LLC.RecTExists) :
    LpCmpAlt hL := fun _ _ => ⟨⟨⟩⟩

theorem cg_without_comparison (hL : UpperTheory.Zero.LLC.RecTExists) :
    CgCmpAlt hL := fun _ _ _ => ⟨⟨⟩⟩

theorem lp_subsingleton (D : D7) : Subsingleton (LPTiedPlaceholder D) :=
  ⟨by intro a b; cases a; cases b; rfl⟩

theorem cg_subsingleton (D : D7) : Subsingleton (NTiedGPlaceholder D) :=
  ⟨by intro a b; cases a; cases b; rfl⟩

theorem arch_without_literature_hypotheses (hL : UpperTheory.Zero.LLC.RecTExists) :
    ArchimedeanComparison' hL :=
  { pht := GlobalTheory.PhtCompare.phtCmp
    lp := lp_without_comparison hL
    cg := cg_without_comparison hL }

#print axioms lp_without_comparison
#print axioms cg_without_comparison
#print axioms arch_without_literature_hypotheses

end TrojanRHOriginal
