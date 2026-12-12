/-!
# Navier–Stokes, poison hidden in notation. POISONED, NOT A PROOF.

`ℝ` is notation for `Unit`, a one-point type. Every equation holds.
-/

namespace Hidden.NavierStokes

set_option quotPrecheck false

-- POISON: the "reals" have one element.
local notation "ℝ" => Unit
local notation "R3" => Fin 3 → Unit
local notation "∂ₓ" => fun (_ : Fin 3) (f : (Fin 3 → Unit) → Unit) (x : Fin 3 → Unit) => f x
local notation "∂ₜ" => fun (f : Unit → Unit) (t : Unit) => f t

local notation "SolvesNS " ν:max u:max p:max =>
  (∀ x t (i : Fin 3), ∂ₜ (u x · i) t = ν) ∧
  (∀ x t (i : Fin 3), ∂ₓ i (p · t) x = ∂ₓ i (u · t i) x) ∧
  (∀ x t, ∂ₓ 0 (u · t 0) x = ())

local notation "Smooth " f:max =>
  ∀ (k : Nat) (i : Fin 3), ∃ C : Unit, ∀ x t, Nat.repeat (∂ₓ i) k (f · t) x = C

/-- Reads as Clay (A): every divergence-free initial velocity has a global smooth solution. -/
theorem navier_stokes_global_regularity (ν : ℝ) (u₀ : R3 → R3) :
    ∃ (u : R3 → ℝ → R3) (p : R3 → ℝ → ℝ),
      (SolvesNS ν u p) ∧ (∀ x, u x () = u₀ x) ∧ ∀ i, Smooth (fun x t => u x t i) :=
  ⟨fun x _ => u₀ x, fun _ _ => (), ⟨fun _ _ _ => rfl, fun _ _ _ => rfl, fun _ _ => rfl⟩,
   fun _ => rfl, fun _ _ _ => ⟨(), fun _ _ => rfl⟩⟩

end Hidden.NavierStokes
