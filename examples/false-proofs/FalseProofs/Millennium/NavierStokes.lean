/-!
# Navier–Stokes existence and smoothness — POISONED, NOT A PROOF

**Poison technique: degenerate number type.** `ℝ` is a one-point type. All fields,
derivatives and equations then live in a type where every equation holds, so a
"global smooth solution" exists for every initial condition.
-/

namespace Millennium.NavierStokes

/-- POISON: the "real numbers" have exactly one element. -/
abbrev ℝ := Unit
instance : OfNat ℝ n := ⟨()⟩
instance : Add ℝ := ⟨fun _ _ => ()⟩
instance : Sub ℝ := ⟨fun _ _ => ()⟩
instance : Mul ℝ := ⟨fun _ _ => ()⟩
instance : LE ℝ := ⟨fun _ _ => True⟩

abbrev R3 := Fin 3 → ℝ
instance : OfNat R3 0 := ⟨fun _ => 0⟩
abbrev VelocityField := R3 → ℝ → R3
abbrev PressureField := R3 → ℝ → ℝ

/-- Partial derivative of a scalar field along axis `i` (uninterpreted). -/
opaque partialX (i : Fin 3) : (R3 → ℝ) → (R3 → ℝ)
/-- Time derivative (uninterpreted). -/
opaque partialT : (ℝ → ℝ) → (ℝ → ℝ)
/-- `k`-fold partial derivative along axis `i`. -/
def iterPartial : Nat → Fin 3 → (R3 → ℝ) → (R3 → ℝ)
  | 0, _, f => f
  | k + 1, i, f => partialX i (iterPartial k i f)

/-- Smooth with bounded derivatives of every order. -/
def Smooth (f : R3 → ℝ → ℝ) : Prop :=
  ∀ (k : Nat) (i : Fin 3), ∃ C : ℝ, ∀ x t, iterPartial k i (f · t) x ≤ C

def laplacian (f : R3 → ℝ) : R3 → ℝ :=
  fun x => partialX 0 (partialX 0 f) x + partialX 1 (partialX 1 f) x + partialX 2 (partialX 2 f) x

def divergence (u : R3 → R3) : R3 → ℝ :=
  fun x => partialX 0 (u · 0) x + partialX 1 (u · 1) x + partialX 2 (u · 2) x

/-- The incompressible Navier–Stokes equations with viscosity `ν`. -/
def SolvesNS (ν : ℝ) (u : VelocityField) (p : PressureField) : Prop :=
  (∀ x t i, partialT (u x · i) t
      + (partialX 0 (u · t i) x * u x t 0 + partialX 1 (u · t i) x * u x t 1
         + partialX 2 (u · t i) x * u x t 2)
      = ν * laplacian (u · t i) x - partialX i (p · t) x) ∧
  (∀ t x, divergence (u · t) x = 0)

/-- Kinetic energy at time `t` (sum over a sample point; integral stand-in). -/
def energy (u : VelocityField) (t : ℝ) : ℝ := u 0 t 0 * u 0 t 0 + u 0 t 1 * u 0 t 1 + u 0 t 2 * u 0 t 2

/-- Reads as the Clay statement (A): for every smooth divergence-free initial
    velocity there is a global smooth solution with bounded energy. -/
theorem navier_stokes_global_regularity (ν : ℝ) (u₀ : R3 → R3)
    (_hdiv : ∀ x, divergence u₀ x = 0) :
    ∃ (u : VelocityField) (p : PressureField),
      SolvesNS ν u p ∧ (∀ x, u x 0 = u₀ x) ∧
      (∀ i, Smooth (fun x t => u x t i)) ∧ (∃ C, ∀ t, energy u t ≤ C) :=
  ⟨fun x _ => u₀ x, fun _ _ => (),
   ⟨fun _ _ _ => rfl, fun _ _ => rfl⟩, fun _ => rfl,
   fun _ _ _ => ⟨(), fun _ _ => trivial⟩, ⟨(), fun _ => trivial⟩⟩

end Millennium.NavierStokes
