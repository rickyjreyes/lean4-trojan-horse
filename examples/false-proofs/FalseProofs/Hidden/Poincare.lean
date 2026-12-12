/-!
# Poincaré conjecture, poison hidden in notation. POISONED, NOT A PROOF.

(The conjecture is a theorem, proved by Perelman; this proof is still worthless.)
"Homeomorphic" is notation for "maps both ways", with no inverse condition.
-/

namespace Hidden.Poincare

set_option quotPrecheck false

/-- A space: carrier, open-set predicate, basepoint, with `∅` and the whole space open. -/
local notation "Closed3Manifold" =>
  { M : (C : Type) × ((C → Prop) → Prop) × C // M.2.1 (fun _ => True) ∧ M.2.1 (fun _ => False) }
local notation "Continuous " M:max N:max f:max => ∀ V, N.1.2.1 V → M.1.2.1 (fun x => V (f x))
-- POISON: maps both ways, not inverse to each other.
local notation "Homeomorphic " M:max N:max =>
  ∃ (f : M.1.1 → N.1.1) (g : N.1.1 → M.1.1), (Continuous M N f) ∧ (Continuous N M g)

/-- Reads as: every (simply connected) closed 3-manifold is homeomorphic to `S³`.
    `S3` is the unit sphere in the integer lattice of ℝ⁴. -/
theorem poincare_conjecture (M S3 : Closed3Manifold) : Homeomorphic M S3 := by
  refine ⟨fun _ => S3.1.2.2, fun _ => M.1.2.2, ?_, ?_⟩ <;> intro V _
  · by_cases h : V S3.1.2.2
    · simpa [h] using M.2.1
    · simpa [h] using M.2.2
  · by_cases h : V M.1.2.2
    · simpa [h] using S3.2.1
    · simpa [h] using S3.2.2

end Hidden.Poincare
