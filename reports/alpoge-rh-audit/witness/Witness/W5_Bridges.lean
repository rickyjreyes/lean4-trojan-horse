import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.GeoTiedPGraft
import Formalism.SharpRestriction.Divisibility.HeightShare
import Witness.W3_Contracts
/-!
# W5 — literature bridges evaluated on the degenerate model

The submission phrases five classical theorems as `Prop`s over an abstract
`DV.Geo` (`Formalism.MainNotions.HeightShare`).  On `G := geoDegenerate ℚ Unit`
(the model that `famFlJ`/`divXFl` instantiate) we decide each one using the
unmodified compiled constants:

* `AsymptoticRiemannRoch G`  — FALSE (`h⁰ ≡ 1` while `inter(L,…,L)=6`, dim 3).
* `GloballyGeneratedNef G`   — FALSE (`0` is nef and big but `inter(0,…,0)=0`).
* `KawamataViehwegVanishing G` — TRUE, vacuously (`hdim ≡ 0`).
* `ArithmeticHilbertSamuel G`  — TRUE, vacuously (`arVol ≡ arTop ≡ 0`).
* hence `¬ AdmG G`, and `ShareGeneral G C` holds for every `C` by ex falso:
  every statement guarded by `AdmG`/`admitted` is vacuous on this model.
-/
open Formalism.BasicNotions Formalism.L2.Geo Formalism.MainNotions.HeightShare

noncomputable section
namespace W5
open W3

theorem inter_lam : (G.inter 3 (fun _ => lam) : ℝ) = 6 := by
  rw [geoFl_inter]; convert flagDeg_lam using 2

theorem inter_zero : G.inter 3 (fun _ => 0) = 0 := by
  have := inter_not_multilinear.2
  have h := inter_first_slot_only 3 (fun i => if i.1 = 1 then lam else 0) (fun _ => 0) (fun hd => by simp)
  rw [← h]; exact this

theorem not_asymptoticRiemannRoch : ¬ AsymptoticRiemannRoch G := by
  intro h
  obtain ⟨C, hC⟩ := h 3 lam (by decide) trivial
  have hfr : ∀ τ : ℕ, (Module.finrank ℚ (G.H0 3 (τ • lam)) : ℝ) = 1 := by
    intro τ
    show (Module.finrank ℚ (⊤ : Submodule ℚ ℚ) : ℝ) = 1
    simp
  have hd : G.dim 3 = 3 := dim3
  -- τ := k with k large: |1 - k^3| ≤ C k^2 fails.
  set k : ℕ := Nat.ceil |C| + 2 with hk
  have hk1 : (1 : ℕ) ≤ k := by omega
  have := hC k hk1
  rw [hfr, inter_lam, hd] at this
  have hkR : (|C| + 2 : ℝ) ≤ k := by
    rw [hk]; push_cast; linarith [Nat.le_ceil |C|]
  have hk0 : (2 : ℝ) ≤ k := by linarith [abs_nonneg C]
  have e : (1 : ℝ) - 6 * (k : ℝ) ^ 3 / (Nat.factorial 3 : ℝ) = 1 - (k:ℝ)^3 := by
    norm_num [Nat.factorial]
  rw [e, show (3:ℕ) - 1 = 2 from rfl] at this
  have h1 : (k:ℝ)^3 - 1 ≤ C * (k:ℝ)^2 :=
    le_trans (by rw [abs_sub_comm]; exact le_abs_self _) this
  have hC' : C * (k:ℝ)^2 ≤ |C| * (k:ℝ)^2 := by
    exact mul_le_mul_of_nonneg_right (le_abs_self C) (by positivity)
  have : (k:ℝ)^3 - 1 > |C| * (k:ℝ)^2 := by
    have : (k:ℝ)^3 ≥ (|C| + 2) * (k:ℝ)^2 := by
      have : (k:ℝ)^3 = k * k^2 := by ring
      rw [this]; exact mul_le_mul_of_nonneg_right hkR (by positivity)
    nlinarith
  linarith

theorem not_globallyGeneratedNef : ¬ GloballyGeneratedNef G := by
  intro h
  have := (h.2.1 3 0 trivial).1 trivial
  rw [show (fun _ : Fin (G.dim 3) => (0 : G.Dv 3)) = (fun _ => 0) from rfl, inter_zero] at this
  exact lt_irrefl 0 this

theorem kawamataViehweg_holds : KawamataViehwegVanishing G :=
  fun _ _ _ _ _ _ => rfl

theorem arithmeticHilbertSamuel_holds : ArithmeticHilbertSamuel G :=
  fun _ _ _ _ _ _ _ _ _ _ => rfl

theorem not_admG : ¬ AdmG G := fun h => not_asymptoticRiemannRoch h.2.2.2.2.2.1

/-- Every conclusion guarded by `AdmG` is vacuous on the degenerate model. -/
theorem shareGeneral_vacuous [NumberField.IsTotallyComplex ℚ] (C : ℝ) : ShareGeneral G C :=
  fun h => absurd h not_admG

end W5

#print axioms W5.not_asymptoticRiemannRoch
#print axioms W5.not_globallyGeneratedNef
#print axioms W5.kawamataViehweg_holds
#print axioms W5.arithmeticHilbertSamuel_holds
#print axioms W5.not_admG
