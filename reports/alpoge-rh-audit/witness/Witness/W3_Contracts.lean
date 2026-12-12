import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.GeoTiedPGraft
import Formalism.DegreeFormula.PointDegree.FlagDeg
/-!
# W3 — contract counterexamples, evaluated on the submission's own constants

Every statement below is about the *unmodified* compiled constants of
homeowmorphism/riemann-hypothesis-original @ dfb571f (as-published 40e56ba);
nothing is redefined.  `G := geoDegenerate ℚ Unit`.
Each `theorem` names the property an algebro-geometric `DV.Geo` model is
supposed to satisfy and proves that the degenerate instance violates it.
-/
open Formalism.BasicNotions Formalism.L2.Geo

noncomputable section
namespace W3

instance : StarRing ℚ := starRingOfComm

abbrev G := geoDegenerate ℚ Unit
abbrev G0 := geoDegenerateNoTau ℚ

/-- (C1) Effectivity is not a salient cone: `Eff Δ ∧ Eff (-Δ)` with `Δ ≠ 0`. -/
theorem eff_not_salient : ∃ Δ : G.Dv 2, Δ ≠ 0 ∧ G.Eff 2 Δ ∧ G.Eff 2 (-Δ) :=
  ⟨fun _ _ => 1, fun h => absurd (congrFun (congrFun h ()) 0) (by show (1:ℤ) ≠ 0; decide), trivial, trivial⟩

/-- (C2) Riemann–Roch spaces do not shrink: `H⁰(-Δ) = ⊤` for every `Δ`, and the
model's `H⁰` is the whole (infinite-over-nothing) function field. -/
theorem H0_top (Δ : G.Dv 2) : G.H0 2 (-Δ) = ⊤ := rfl

/-- (C2') In the no-τ variant, `H⁰ = ⊥` even for `Δ = 0`, so the constant
function `1 ∉ H⁰(0)`. -/
theorem H0_bot_one : (1 : G0.Fn (show G0.Var from (3:ℕ))) ∉ G0.H0 (show G0.Var from (3:ℕ)) 0 := by
  show (1 : ℚ) ∉ (⊥ : Submodule ℚ ℚ); simp

/-- (C3) `big` / `nef` / `bpf` are vacuous: the zero divisor is big. -/
theorem zero_big : G.big 2 0 ∧ G.nef 2 0 := ⟨trivial, trivial⟩

/-- (C4) `vanishOn` is vacuous: the unit function vanishes on every cycle. -/
theorem one_vanishes (c : G.Cl 2) : G.vanishOn 2 0 1 c := trivial

/-- (C5) Arithmetic volume is identically zero while every adelic divisor is nef. -/
theorem arVol_zero (L : G.Adl 2) : G.arVol 2 L = 0 ∧ G.nefA 2 L := ⟨rfl, trivial⟩

/-- (C6) The "intersection number" reads only the first slot. -/
theorem inter_first_slot_only (N : ℕ) (v w : Fin (G.dim N) → G.Dv N)
    (h : ∀ hd : 0 < G.dim N, v ⟨0, hd⟩ = w ⟨0, hd⟩) : G.inter N v = G.inter N w := by
  show (if h : 0 < Formalism.DegreeFormula.dimFl Unit N then _ else _) =
       (if h : 0 < Formalism.DegreeFormula.dimFl Unit N then _ else _)
  split_ifs with hd
  · rw [h hd]
  · rfl

theorem dim3 : G.dim 3 = 3 := by decide

/-- weight `λ = (2,1,0)` on the flag variety of `GL₃` (`dim = 3`). -/
def lam : Unit → Fin 3 → ℤ := fun _ i => 2 - (i : ℤ)

theorem flagDeg_lam [DecidableEq Unit] :
    Formalism.DegreeFormula.flagDeg Unit 3 (fun τ i => (lam τ i : ℝ)) = 6 := by
  rw [Formalism.DegreeFormula.flagDegFormula_statement]
  simp [Formalism.DegreeFormula.weylProd, Formalism.DegreeFormula.dimFl, Fin.prod_univ_three, lam,
    Nat.factorial]
  norm_num

/-- (C6') Concrete failure of multilinearity and symmetry:
`inter(λ,0,0) = 6` although a multilinear form vanishes when a slot is `0`,
and `inter(0,λ,0) = 0 ≠ 6`. -/
theorem inter_not_multilinear :
    G.inter 3 (fun i => if i.1 = 0 then lam else 0) = 6 ∧
    G.inter 3 (fun i => if i.1 = 1 then lam else 0) = 0 := by
  have h6 : ((G.inter 3 (fun _ => lam) : ℤ) : ℝ) = 6 := by
    rw [geoFl_inter]; convert flagDeg_lam using 2
  have h0 : ((G.inter 3 (fun _ => 0) : ℤ) : ℝ) = 0 := by
    have := geoFl_inter ℚ Unit 3 0
    rw [this]
    simp [Formalism.DegreeFormula.flagDeg, Formalism.DegreeFormula.linRoot,
      Formalism.DegreeFormula.dimFl, Formalism.DegreeFormula.degFl]
  constructor
  · have := inter_first_slot_only 3 (fun i => if i.1 = 0 then lam else 0) (fun _ => lam)
      (fun hd => by simp)
    exact_mod_cast this ▸ h6
  · have := inter_first_slot_only 3 (fun i => if i.1 = 1 then lam else 0) (fun _ => 0)
      (fun hd => by simp)
    exact_mod_cast this ▸ h0

end W3

#print axioms W3.eff_not_salient
#print axioms W3.H0_bot_one
#print axioms W3.inter_first_slot_only
#print axioms W3.inter_not_multilinear
