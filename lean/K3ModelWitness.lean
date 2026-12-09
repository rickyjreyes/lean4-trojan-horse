import Lean

-- Isolated literal field from the pinned Atlas K3 definition, not an upstream import.
def k3SourceBilinForm : (Fin 22 → Int) → (Fin 22 → Int) → Int := fun _ _ => 0

def k3FirstBasis : Fin 22 → Int := fun i => if i = 0 then 1 else 0

theorem k3FirstBasis_ne_zero : k3FirstBasis ≠ (fun _ => 0) := by
  intro h
  have h0 := congrFun h (0 : Fin 22)
  simp [k3FirstBasis] at h0

theorem k3Source_has_nontrivial_radical :
    ∃ x : Fin 22 → Int, x ≠ (fun _ => 0) ∧ ∀ y, k3SourceBilinForm x y = 0 :=
  ⟨k3FirstBasis, k3FirstBasis_ne_zero, fun _ => rfl⟩

#print axioms k3Source_has_nontrivial_radical
